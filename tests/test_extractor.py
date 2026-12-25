from src.extraction.lexicon_extractor import find_terms, METHODS, DATASETS, sentences

def test_lexicon_matching():
    assert "transformer" in find_terms("We use a Transformer model.", METHODS)
    assert "cora" in find_terms("Experiments use the Cora dataset.", DATASETS)

def test_sentence_split():
    assert len(sentences("First sentence. Second sentence!")) == 2
