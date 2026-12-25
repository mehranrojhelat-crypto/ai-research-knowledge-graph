from pathlib import Path
import os
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")
<<<<<<< HEAD
=======

>>>>>>> d91a03bdde74249907e22f28233363691144465a
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
GRAPH_DATA_DIR = DATA_DIR / "graphs"
BENCHMARK_DIR = DATA_DIR / "benchmark"
<<<<<<< HEAD
LOG_DIR = PROJECT_ROOT / "logs"
for path in (RAW_DATA_DIR, PROCESSED_DATA_DIR, GRAPH_DATA_DIR, BENCHMARK_DIR, LOG_DIR):
    path.mkdir(parents=True, exist_ok=True)

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(DATA_DIR / 'ai_knowledge.db').as_posix()}")
OPENALEX_BASE_URL = "https://api.openalex.org"
OPENALEX_API_KEY = os.getenv("OPENALEX_API_KEY", "")
OPENALEX_MAILTO = os.getenv("OPENALEX_MAILTO", "")
START_YEAR = int(os.getenv("START_YEAR", "2020"))
END_YEAR = int(os.getenv("END_YEAR", "2026"))
MAX_PAPERS = int(os.getenv("MAX_PAPERS", "2000"))
PER_PAGE = min(int(os.getenv("OPENALEX_PER_PAGE", "100")), 200)
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "40"))
RESEARCH_TOPICS = ["Machine Learning", "Natural Language Processing", "Graph Neural Networks", "Deep Learning"]
ENTITY_TYPES = ["paper", "author", "institution", "method", "dataset", "task", "topic"]
=======

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/ai_knowledge"
)

OPENALEX_BASE_URL = "https://api.openalex.org"
OPENALEX_API_KEY = os.getenv("OPENALEX_API_KEY", "")

START_YEAR = 2020
END_YEAR = 2026
MAX_PAPERS = 2000

RESEARCH_TOPICS = [
    "Machine Learning",
    "Natural Language Processing",
    "Graph Neural Networks",
    "Deep Learning",
]

GRAPH_NODE_TYPES = [
    "paper", "author", "institution", "method", "dataset", "task", "topic"
]

for directory in [RAW_DATA_DIR, PROCESSED_DATA_DIR, GRAPH_DATA_DIR, BENCHMARK_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
>>>>>>> d91a03bdde74249907e22f28233363691144465a
