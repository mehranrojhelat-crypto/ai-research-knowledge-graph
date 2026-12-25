<<<<<<< HEAD
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS entities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL CHECK(entity_type IN ('paper','author','institution','method','dataset','task','topic')),
    canonical_name TEXT NOT NULL,
    external_id TEXT,
    description TEXT,
    normalized_name TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(entity_type, normalized_name),
    UNIQUE(entity_type, external_id)
);
CREATE INDEX IF NOT EXISTS idx_entities_type ON entities(entity_type);
CREATE INDEX IF NOT EXISTS idx_entities_name ON entities(normalized_name);

CREATE TABLE IF NOT EXISTS papers (
    entity_id INTEGER PRIMARY KEY REFERENCES entities(id) ON DELETE CASCADE,
    doi TEXT,
    openalex_id TEXT UNIQUE,
    publication_year INTEGER,
    title TEXT NOT NULL,
    abstract TEXT,
    cited_by_count INTEGER NOT NULL DEFAULT 0,
    publication_date TEXT,
    type TEXT,
    landing_page_url TEXT,
    raw_json_path TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_papers_year ON papers(publication_year);
CREATE INDEX IF NOT EXISTS idx_papers_citations ON papers(cited_by_count DESC);

CREATE TABLE IF NOT EXISTS entity_aliases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id INTEGER NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    alias TEXT NOT NULL,
    normalized_alias TEXT NOT NULL,
    source TEXT,
    UNIQUE(entity_id, normalized_alias)
);
CREATE INDEX IF NOT EXISTS idx_alias_normalized ON entity_aliases(normalized_alias);

CREATE TABLE IF NOT EXISTS relation_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    relation_name TEXT NOT NULL UNIQUE,
    source_type TEXT NOT NULL,
    target_type TEXT NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS knowledge_triples (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    relation_type_id INTEGER NOT NULL REFERENCES relation_types(id),
    object_id INTEGER NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    confidence REAL NOT NULL DEFAULT 1.0 CHECK(confidence >= 0 AND confidence <= 1),
    extraction_method TEXT NOT NULL DEFAULT 'openalex',
    is_verified INTEGER NOT NULL DEFAULT 0 CHECK(is_verified IN (0,1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(subject_id, relation_type_id, object_id),
    CHECK(subject_id <> object_id)
);
CREATE INDEX IF NOT EXISTS idx_triples_subject ON knowledge_triples(subject_id);
CREATE INDEX IF NOT EXISTS idx_triples_object ON knowledge_triples(object_id);
CREATE INDEX IF NOT EXISTS idx_triples_relation ON knowledge_triples(relation_type_id);

CREATE TABLE IF NOT EXISTS triple_evidence (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    triple_id INTEGER NOT NULL REFERENCES knowledge_triples(id) ON DELETE CASCADE,
    paper_id INTEGER REFERENCES papers(entity_id) ON DELETE SET NULL,
    evidence_text TEXT,
    evidence_location TEXT,
    source_url TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(triple_id, paper_id, evidence_text)
);

CREATE TABLE IF NOT EXISTS ingestion_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    query TEXT,
    started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at TEXT,
    status TEXT NOT NULL DEFAULT 'running',
    records_fetched INTEGER NOT NULL DEFAULT 0,
    records_inserted INTEGER NOT NULL DEFAULT 0,
    error_message TEXT
);

CREATE TABLE IF NOT EXISTS entity_embeddings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id INTEGER NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    model_name TEXT NOT NULL,
    dimension INTEGER NOT NULL,
    vector_path TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(entity_id, model_name)
);

CREATE VIEW IF NOT EXISTS v_paper_summary AS
SELECT e.id AS entity_id, p.openalex_id, p.title, p.publication_year,
       p.cited_by_count, e.canonical_name
FROM papers p JOIN entities e ON e.id = p.entity_id;

CREATE VIEW IF NOT EXISTS v_triple_summary AS
SELECT t.id, s.canonical_name AS subject, rt.relation_name AS relation,
       o.canonical_name AS object, t.confidence, t.extraction_method
FROM knowledge_triples t
JOIN entities s ON s.id=t.subject_id
JOIN relation_types rt ON rt.id=t.relation_type_id
JOIN entities o ON o.id=t.object_id;

-- Enforce the endpoint types declared by each relation type.
CREATE TRIGGER IF NOT EXISTS trg_validate_triple_types
BEFORE INSERT ON knowledge_triples
BEGIN
    SELECT CASE WHEN (SELECT entity_type FROM entities WHERE id=NEW.subject_id) !=
                          (SELECT source_type FROM relation_types WHERE id=NEW.relation_type_id)
        THEN RAISE(ABORT, 'Invalid subject type for relation') END;
    SELECT CASE WHEN (SELECT entity_type FROM entities WHERE id=NEW.object_id) !=
                          (SELECT target_type FROM relation_types WHERE id=NEW.relation_type_id)
        THEN RAISE(ABORT, 'Invalid object type for relation') END;
END;
=======
-- ======================
-- AI Research Knowledge Graph - Schema (SQLite)
-- ======================

PRAGMA foreign_keys = ON;

-- موجودیت‌های اصلی
CREATE TABLE IF NOT EXISTS entities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL,          -- paper, author, institution, method, dataset, task, topic
    canonical_name TEXT NOT NULL,
    external_id TEXT,                   -- مثلاً OpenAlex ID
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_entities_type_name 
ON entities(entity_type, canonical_name);

-- اطلاعات اختصاصی مقالات
CREATE TABLE IF NOT EXISTS papers (
    entity_id INTEGER PRIMARY KEY,
    doi TEXT,
    openalex_id TEXT,
    publication_year INTEGER,
    abstract TEXT,
    cited_by_count INTEGER DEFAULT 0,
    source_url TEXT,
    FOREIGN KEY (entity_id) REFERENCES entities(id) ON DELETE CASCADE
);

-- نام‌های جایگزین
CREATE TABLE IF NOT EXISTS entity_aliases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id INTEGER NOT NULL,
    alias TEXT NOT NULL,
    FOREIGN KEY (entity_id) REFERENCES entities(id) ON DELETE CASCADE
);

-- انواع روابط
CREATE TABLE IF NOT EXISTS relation_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    relation_name TEXT NOT NULL UNIQUE,   -- WRITES, USES, PROPOSES, EVALUATED_ON, ...
    source_type TEXT,
    target_type TEXT
);

-- سه‌تایی‌های دانش
CREATE TABLE IF NOT EXISTS knowledge_triples (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL,
    relation_type_id INTEGER NOT NULL,
    object_id INTEGER NOT NULL,
    confidence REAL DEFAULT 1.0,
    extraction_method TEXT,               -- openalex, llm, rule, ...
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (subject_id) REFERENCES entities(id) ON DELETE CASCADE,
    FOREIGN KEY (relation_type_id) REFERENCES relation_types(id),
    FOREIGN KEY (object_id) REFERENCES entities(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_triples_subject ON knowledge_triples(subject_id);
CREATE INDEX IF NOT EXISTS idx_triples_object ON knowledge_triples(object_id);

-- شواهد متنی
CREATE TABLE IF NOT EXISTS triple_evidence (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    triple_id INTEGER NOT NULL,
    paper_id INTEGER,
    evidence_text TEXT,
    FOREIGN KEY (triple_id) REFERENCES knowledge_triples(id) ON DELETE CASCADE,
    FOREIGN KEY (paper_id) REFERENCES papers(entity_id) ON DELETE SET NULL
);
>>>>>>> d91a03bdde74249907e22f28233363691144465a
