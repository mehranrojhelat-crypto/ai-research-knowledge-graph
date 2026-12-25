"""Convert OpenAlex work records to normalized project records."""
import json
import re
from pathlib import Path
from typing import Iterable


def normalize_name(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip()).casefold()


def reconstruct_abstract(inverted_index: dict | None) -> str | None:
    if not inverted_index:
        return None
    positions = {}
    for word, offsets in inverted_index.items():
        for offset in offsets:
            positions[offset] = word
    return " ".join(positions[i] for i in sorted(positions))


def normalize_work(work: dict) -> dict:
    authors = []
    for authorship in work.get("authorships", []) or []:
        author = authorship.get("author") or {}
        if author.get("id") and author.get("display_name"):
            institutions = []
            for inst in authorship.get("institutions", []) or []:
                if inst.get("id"):
                    institutions.append({"id": inst["id"], "name": inst.get("display_name") or "Unknown institution"})
            authors.append({"id": author["id"], "name": author["display_name"], "institutions": institutions})
    topics = []
    for topic in work.get("topics", []) or []:
        if topic.get("id") and topic.get("display_name"):
            topics.append({"id": topic["id"], "name": topic["display_name"]})
    return {
        "openalex_id": work.get("id"),
        "doi": work.get("doi"),
        "title": work.get("title") or "Untitled",
        "publication_year": work.get("publication_year"),
        "publication_date": work.get("publication_date"),
        "type": work.get("type"),
        "cited_by_count": work.get("cited_by_count") or 0,
        "abstract": reconstruct_abstract(work.get("abstract_inverted_index")),
        "landing_page_url": work.get("primary_location", {}).get("landing_page_url") if work.get("primary_location") else None,
        "authors": authors,
        "topics": topics,
        "referenced_works": work.get("referenced_works", []) or [],
    }


def read_jsonl(path: str | Path) -> Iterable[dict]:
    with Path(path).open(encoding="utf-8") as file:
        for line in file:
            if line.strip():
                yield json.loads(line)
