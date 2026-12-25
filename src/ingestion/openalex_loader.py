"""Resilient OpenAlex Works downloader. Saves raw API records as JSONL."""
import json
import logging
import time
from pathlib import Path
from typing import Iterator
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from src.config import OPENALEX_BASE_URL, OPENALEX_API_KEY, OPENALEX_MAILTO, RAW_DATA_DIR, START_YEAR, END_YEAR, PER_PAGE, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)


def build_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(total=5, connect=5, read=5, backoff_factor=1.0,
                  status_forcelist=[429, 500, 502, 503, 504],
                  allowed_methods=["GET"], raise_on_status=False)
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.headers.update({"User-Agent": "AI-Research-KG/0.2 (mailto:research@example.com)"})
    return session


def iter_openalex_works(query: str, max_results: int = 300, start_year: int = START_YEAR,
                         end_year: int = END_YEAR, per_page: int = PER_PAGE) -> Iterator[dict]:
    if max_results <= 0:
        return
    session = build_session()
    cursor = "*"
    yielded = 0
    while yielded < max_results:
        params = {
            "search": query,
            "filter": f"from_publication_date:{start_year}-01-01,to_publication_date:{end_year}-12-31",
            "per-page": min(per_page, 200),
            "cursor": cursor,
        }
        if OPENALEX_MAILTO:
            params["mailto"] = OPENALEX_MAILTO
        if OPENALEX_API_KEY:
            params["api_key"] = OPENALEX_API_KEY
        response = session.get(f"{OPENALEX_BASE_URL}/works", params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        payload = response.json()
        works = payload.get("results", [])
        if not works:
            break
        for work in works:
            if yielded >= max_results:
                break
            yield work
            yielded += 1
        cursor = payload.get("meta", {}).get("next_cursor")
        if not cursor:
            break
        time.sleep(0.15)


def download_topic(query: str, max_results: int = 300, output_path: Path | None = None) -> Path:
    output_path = output_path or RAW_DATA_DIR / f"openalex_{slugify(query)}.jsonl"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    count = 0
    with output_path.open("w", encoding="utf-8") as file:
        for work in iter_openalex_works(query, max_results=max_results):
            work_id = work.get("id")
            if not work_id or work_id in seen:
                continue
            seen.add(work_id)
            file.write(json.dumps(work, ensure_ascii=False) + "\n")
            count += 1
    logger.info("Saved %s unique works to %s", count, output_path)
    print(f"Saved {count} unique works: {output_path}")
    return output_path


def slugify(value: str) -> str:
    return "_".join(value.lower().replace('&', 'and').split())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    topics = ["graph neural networks", "natural language processing", "machine learning"]
    for topic in topics:
        download_topic(topic, max_results=200)
