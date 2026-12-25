from src.evaluation.metrics import ranking_metrics

def test_ranking_metrics():
    result = ranking_metrics([1, 2, 10])
    assert result["Hits@1"] == 1/3
    assert result["Hits@3"] == 2/3
