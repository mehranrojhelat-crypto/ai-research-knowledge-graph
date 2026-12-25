"""Conservative, auditable lexicon-based extraction starter.

This is a baseline, not a production relation extractor. Every extracted edge
stores its supporting sentence and should be manually audited before research use.
"""
import re
from pathlib import Path
from src.database import get_connection, initialize_database
from src.ingestion.ingest_sqlite import upsert_entity, relation_id, add_triple

METHODS = {
    "transformer": ["transformer", "transformers"],
    "bert": ["bert", "bidirectional encoder representations from transformers"],
    "gpt": ["gpt", "generative pre-trained transformer"],
    "graph neural network": ["graph neural network", "graph neural networks", "gnn", "gnns"],
    "graph convolutional network": ["graph convolutional network", "graph convolutional networks", "gcn"],
    "convolutional neural network": ["convolutional neural network", "convolutional neural networks", "cnn"],
    "lstm": ["lstm", "long short-term memory"],
    "random forest": ["random forest", "random forests"],
}
DATASETS = {
    "glue": ["glue benchmark", "glue"],
    "squad": ["squad", "stanford question answering dataset"],
    "imagenet": ["imagenet"],
    "cora": ["cora dataset", "cora"],
    "citeseer": ["citeseer"],
    "pubmed": ["pubmed dataset", "pubmed"],
    "mnist": ["mnist"],
}
TASKS = ["node classification", "text classification", "image classification",
         "question answering", "named entity recognition", "link prediction",
         "machine translation", "sentiment analysis"]


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text or "") if s.strip()]


def find_terms(text, lexicon):
    found = []
    lower = text.casefold()
    for canonical, aliases in lexicon.items():
        if any(re.search(r"(?<![a-z0-9])" + re.escape(alias.casefold()) + r"(?![a-z0-9])", lower) for alias in aliases):
            found.append(canonical)
    return found


def extract_for_paper(paper_entity_id: int) -> int:
    initialize_database()
    created = 0
    with get_connection() as conn:
        paper = conn.execute("SELECT title,abstract FROM papers WHERE entity_id=?", (paper_entity_id,)).fetchone()
        if not paper:
            raise ValueError(f"Unknown paper entity id: {paper_entity_id}")
        for sentence in sentences(paper["abstract"]):
            methods = find_terms(sentence, METHODS)
            datasets = find_terms(sentence, DATASETS)
            tasks = [task for task in TASKS if re.search(r"(?<![a-z0-9])" + re.escape(task) + r"(?![a-z0-9])", sentence.casefold())]
            method_ids = {name: upsert_entity(conn, "method", name) for name in methods}
            dataset_ids = {name: upsert_entity(conn, "dataset", name) for name in datasets}
            task_ids = {name: upsert_entity(conn, "task", name) for name in tasks}

            action = sentence.casefold()
            paper_relation = "PROPOSES" if any(w in action for w in ["we propose", "we introduce", "proposed a", "introduce a"]) else "USES"
            for method_id in method_ids.values():
                before = conn.total_changes
                add_triple(conn, paper_entity_id, relation_id(conn, paper_relation), method_id, "lexicon")
                triple = conn.execute("SELECT id FROM knowledge_triples WHERE subject_id=? AND relation_type_id=? AND object_id=?",
                                      (paper_entity_id, relation_id(conn, paper_relation), method_id)).fetchone()
                conn.execute("INSERT OR IGNORE INTO triple_evidence(triple_id,paper_id,evidence_text,evidence_location) VALUES(?,?,?,?)",
                             (triple["id"], paper_entity_id, sentence, "abstract"))
                created += int(conn.total_changes > before)
                for dataset_id in dataset_ids.values():
                    add_triple(conn, method_id, relation_id(conn, "EVALUATED_ON"), dataset_id, "lexicon")
                    triple2 = conn.execute("SELECT id FROM knowledge_triples WHERE subject_id=? AND relation_type_id=? AND object_id=?",
                                           (method_id, relation_id(conn, "EVALUATED_ON"), dataset_id)).fetchone()
                    conn.execute("INSERT OR IGNORE INTO triple_evidence(triple_id,paper_id,evidence_text,evidence_location) VALUES(?,?,?,?)",
                                 (triple2["id"], paper_entity_id, sentence, "abstract"))
                for task_id in task_ids.values():
                    add_triple(conn, method_id, relation_id(conn, "ADDRESSES"), task_id, "lexicon")
                    triple3 = conn.execute("SELECT id FROM knowledge_triples WHERE subject_id=? AND relation_type_id=? AND object_id=?",
                                           (method_id, relation_id(conn, "ADDRESSES"), task_id)).fetchone()
                    conn.execute("INSERT OR IGNORE INTO triple_evidence(triple_id,paper_id,evidence_text,evidence_location) VALUES(?,?,?,?)",
                                 (triple3["id"], paper_entity_id, sentence, "abstract"))
    return created


def extract_all_papers(limit: int | None = None):
    with get_connection() as conn:
        sql = "SELECT entity_id FROM papers ORDER BY publication_year DESC"
        if limit:
            sql += f" LIMIT {int(limit)}"
        paper_ids = [r["entity_id"] for r in conn.execute(sql)]
    total = 0
    for paper_id in paper_ids:
        total += extract_for_paper(paper_id)
    return total

if __name__ == "__main__":
    print("Candidate triples added:", extract_all_papers(limit=500))
