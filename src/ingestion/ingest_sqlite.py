"""Load normalized OpenAlex works and author/topic relations into SQLite."""
from pathlib import Path
from src.database import get_connection, initialize_database
from src.preprocessing.normalize_openalex import normalize_work, read_jsonl, normalize_name


def upsert_entity(conn, entity_type: str, name: str, external_id: str | None = None, description: str | None = None) -> int:
    normalized = normalize_name(name)
    # Prefer the stable external identifier when it is available. OpenAlex names
    # can change slightly over time while its IDs remain stable.
    if external_id:
        existing = conn.execute("SELECT id FROM entities WHERE entity_type=? AND external_id=?",
                                (entity_type, external_id)).fetchone()
        if existing:
            conn.execute("""UPDATE entities SET canonical_name=?, normalized_name=?,
                          description=COALESCE(?,description), updated_at=CURRENT_TIMESTAMP WHERE id=?""",
                         (name.strip(), normalized, description, existing["id"]))
            return int(existing["id"])
    conn.execute("""INSERT INTO entities(entity_type,canonical_name,external_id,description,normalized_name)
                   VALUES(?,?,?,?,?) ON CONFLICT(entity_type,normalized_name) DO UPDATE SET
                   external_id=COALESCE(excluded.external_id,entities.external_id),
                   description=COALESCE(excluded.description,entities.description), updated_at=CURRENT_TIMESTAMP""",
                 (entity_type, name.strip(), external_id, description, normalized))
    row = conn.execute("SELECT id FROM entities WHERE entity_type=? AND normalized_name=?", (entity_type, normalized)).fetchone()
    return int(row["id"])


def relation_id(conn, name: str) -> int:
    return int(conn.execute("SELECT id FROM relation_types WHERE relation_name=?", (name,)).fetchone()["id"])


def add_triple(conn, subject: int, relation: int, obj: int, method: str = "openalex") -> None:
    conn.execute("INSERT OR IGNORE INTO knowledge_triples(subject_id,relation_type_id,object_id,extraction_method) VALUES(?,?,?,?)",
                 (subject, relation, obj, method))


def ingest_jsonl(path: str | Path) -> dict:
    initialize_database()
    fetched = inserted = 0
    with get_connection() as conn:
        run = conn.execute("INSERT INTO ingestion_runs(source,query,status) VALUES('OpenAlex',?,'running')", (Path(path).stem,))
        run_id = run.lastrowid
        try:
            for raw in read_jsonl(path):
                fetched += 1
                work = normalize_work(raw)
                paper_id = upsert_entity(conn, "paper", work["title"], work["openalex_id"])
                before = conn.total_changes
                conn.execute("""INSERT INTO papers(entity_id,doi,openalex_id,publication_year,title,abstract,cited_by_count,
                               publication_date,type,landing_page_url) VALUES(?,?,?,?,?,?,?,?,?,?)
                               ON CONFLICT(entity_id) DO UPDATE SET doi=excluded.doi, publication_year=excluded.publication_year,
                               title=excluded.title, abstract=COALESCE(excluded.abstract,papers.abstract),
                               cited_by_count=excluded.cited_by_count, publication_date=excluded.publication_date,
                               type=excluded.type, landing_page_url=excluded.landing_page_url, updated_at=CURRENT_TIMESTAMP""",
                             (paper_id, work["doi"], work["openalex_id"], work["publication_year"], work["title"],
                              work["abstract"], work["cited_by_count"], work["publication_date"], work["type"], work["landing_page_url"]))
                inserted += int(conn.total_changes > before)
                for author in work["authors"]:
                    author_id = upsert_entity(conn, "author", author["name"], author["id"])
                    add_triple(conn, author_id, relation_id(conn, "WRITES"), paper_id)
                    for inst in author["institutions"]:
                        inst_id = upsert_entity(conn, "institution", inst["name"], inst["id"])
                        add_triple(conn, author_id, relation_id(conn, "AFFILIATED_WITH"), inst_id)
                for topic in work["topics"]:
                    topic_id = upsert_entity(conn, "topic", topic["name"], topic["id"])
                    add_triple(conn, paper_id, relation_id(conn, "HAS_TOPIC"), topic_id)
            conn.execute("UPDATE ingestion_runs SET finished_at=CURRENT_TIMESTAMP,status='success',records_fetched=?,records_inserted=? WHERE id=?",
                         (fetched, inserted, run_id))
        except Exception as exc:
            conn.execute("UPDATE ingestion_runs SET finished_at=CURRENT_TIMESTAMP,status='failed',records_fetched=?,records_inserted=?,error_message=? WHERE id=?",
                         (fetched, inserted, str(exc), run_id))
            raise
    return {"fetched": fetched, "inserted_or_updated": inserted}


if __name__ == "__main__":
    from src.config import RAW_DATA_DIR
    files = sorted(RAW_DATA_DIR.glob("openalex_*.jsonl"))
    if not files:
        raise SystemExit("No OpenAlex JSONL files found. Run: python -m src.ingestion.openalex_loader")
    print(ingest_jsonl(files[0]))
