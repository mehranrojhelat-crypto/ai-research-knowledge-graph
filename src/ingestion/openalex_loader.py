import requests
import time
import json
from pathlib import Path
from src.config import RAW_DATA_DIR, MAX_PAPERS, START_YEAR, END_YEAR, RESEARCH_TOPICS

def search_openalex_works(query: str, per_page: int = 50, max_results: int = 300):
    """جستجو در OpenAlex و دریافت مقالات"""
    base_url = "https://api.openalex.org/works"
    results = []
    cursor = "*"
    
    headers = {
        "User-Agent": "AI-Research-KG/1.0 (mailto:mehranrojhelat@gmail.com)"
    }
    
    while len(results) < max_results:
        params = {
            "search": query,
            "filter": f"from_publication_date:{START_YEAR}-01-01,to_publication_date:{END_YEAR}-12-31",
            "per_page": per_page,
            "cursor": cursor,
            "mailto": "mehranrojhelat@gmail.com"
        }
        
        try:
            response = requests.get(base_url, params=params, headers=headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            works = data.get("results", [])
            if not works:
                break
                
            results.extend(works)
            print(f"دریافت شد: {len(results)} مقاله...")
            
            # صفحه بعد
            meta = data.get("meta", {})
            next_cursor = meta.get("next_cursor")
            if not next_cursor:
                break
            cursor = next_cursor
            
            time.sleep(0.3)  # احترام به rate limit
            
        except Exception as e:
            print(f"خطا: {e}")
            break
    
    return results[:max_results]


def save_raw_data(works, filename="openalex_works.json"):
    path = RAW_DATA_DIR / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump(works, f, ensure_ascii=False, indent=2)
    print(f"ذخیره شد در: {path}")
    return path


if __name__ == "__main__":
    all_works = []
    
    # برای شروع فقط روی یک موضوع تمرکز می‌کنیم
    topics = ["Graph Neural Networks"]
    
    for topic in topics:
        print(f"\nدر حال دریافت مقالات مربوط به: {topic}")
        works = search_openalex_works(topic, max_results=300)
        all_works.extend(works)
    
    # حذف مقالات تکراری بر اساس id
    unique_works = {w["id"]: w for w in all_works}.values()
    unique_works = list(unique_works)
    
    print(f"\nتعداد کل مقالات یکتا: {len(unique_works)}")
    save_raw_data(unique_works)