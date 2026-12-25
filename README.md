# AI Research Knowledge Graph

A portfolio project for building a knowledge graph from AI research publications and studying graph-based link prediction.

## Project goals

1. Collect publication metadata from OpenAlex.
2. Store papers, authors, institutions, topics, and typed relations in SQLite.
3. Export the relational graph as a heterogeneous PyTorch Geometric graph.
4. Establish a TransE baseline, then compare it with GNN models such as R-GCN/HGT.
5. Evaluate link prediction with MRR and Hits@K.

## Current implementation status

- [x] Initial repository structure and configuration
- [x] SQLite schema, constraints, indexes, and summary views
- [x] Resilient OpenAlex JSONL downloader with cursor pagination and retries
- [x] OpenAlex abstract reconstruction and record normalization
- [x] SQLite ingestion for papers, authors, institutions, and topics
- [x] Heterogeneous graph export to PyTorch Geometric
- [x] Minimal TransE model, typed negative sampling, and ranking metrics
- [x] Auditable lexicon-based method/dataset/task candidate extraction with evidence
- [x] Unit tests for normalization and metrics
- [ ] Text-based entity/relation extraction (methods, datasets, tasks)
- [ ] R-GCN/HGT training pipeline and robust negative sampling
- [ ] Human-verified evaluation benchmark
- [ ] Streamlit exploration dashboard

## Requirements

- Python 3.11 recommended
- CPU is sufficient for the first ingestion and baseline experiments
- NVIDIA GPU is optional for larger Transformer/GNN experiments

## Setup (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this in the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Configuration

Copy `.env.example` to `.env`. The project defaults to a local SQLite database, so PostgreSQL is not required for the first run.

```env
DATABASE_URL=sqlite:///data/ai_knowledge.db
OPENALEX_MAILTO=your-contact-email@example.com
START_YEAR=2020
END_YEAR=2026
MAX_PAPERS=2000
```

## Run the pipeline

Download a few hundred works per topic:

```powershell
python -m src.ingestion.openalex_loader
```

Load the first downloaded JSONL file into SQLite:

```powershell
python -m src.ingestion.ingest_sqlite
```

Export the graph:

```powershell
python -m src.graph.build_graph
```

Check environment and run tests:

```powershell
python -m src.check_env
pytest -q
```

## Data model

The database stores canonical entities, paper-specific metadata, aliases, typed relation definitions, knowledge triples, evidence, ingestion runs, and embedding references. Each triple has a subject, relation, and object. Source evidence is kept separately so predictions and extracted facts can be audited.

## Research design

Primary task: typed link prediction on an AI research knowledge graph.

Baselines: Common Neighbors (where applicable) and TransE.

GNN candidates: R-GCN first; HGT as an extension if the graph size and compute budget justify it.

Metrics: MRR, Hits@1, Hits@3, Hits@10. Use a held-out edge split and ensure held-out edges are removed from the message-passing graph. Negative samples must respect relation endpoint types. Avoid treating every unobserved triple as a true negative without qualification.

## Important scientific limitation

OpenAlex metadata directly supports paper, author, institution, citation, and topic relationships. It does not reliably provide all method/dataset/task relations. Those require a separate extraction pipeline from abstracts or full text, plus evidence storage and a manually checked evaluation subset. The current ingestion code intentionally does not invent these relations.

## License and data

Check OpenAlex's current data/API terms before redistributing downloaded data. Keep API credentials and personal contact details out of version control.

## Optional first-pass extraction baseline

After ingestion, run:

```powershell
python -m src.extraction.lexicon_extractor
```

This scans abstracts for a small, explicit vocabulary of methods, datasets, and tasks. It records the supporting sentence in `triple_evidence`. It is deliberately conservative and incomplete: dictionary matches are candidate facts, not verified scientific claims. Expand the lexicon and create a manually annotated benchmark before reporting extraction quality.

## Training a TransE baseline

After enough triples have been ingested:

```powershell
python -m src.training.train_transe
```

The training utilities split edges by relation and sample type-compatible negative triples. The first implementation is a baseline and does not yet provide full filtered-ranking evaluation; that should be added before drawing research conclusions.
