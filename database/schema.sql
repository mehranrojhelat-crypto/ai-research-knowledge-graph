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