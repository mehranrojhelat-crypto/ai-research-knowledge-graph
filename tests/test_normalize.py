from src.preprocessing.normalize_openalex import normalize_name, reconstruct_abstract, normalize_work

def test_normalize_name():
    assert normalize_name("  Graph   Neural Networks ") == "graph neural networks"

def test_reconstruct_abstract():
    idx = {"world": [1], "hello": [0], "KG": [2]}
    assert reconstruct_abstract(idx) == "hello world KG"

def test_normalize_work_minimal():
    result = normalize_work({"id":"https://openalex.org/W1", "title":"Paper", "authorships":[], "topics":[]})
    assert result["title"] == "Paper"
    assert result["openalex_id"].endswith("W1")
