from src.chunking import chunk_text, stable_chunk_id

def test_chunk_overlap():
    chunks = chunk_text("one two three four five six", chunk_size=4, overlap=2)
    assert chunks == ["one two three four", "three four five six"]

def test_stable_id_is_repeatable():
    a = stable_chunk_id("a.pdf", 1, 0, "same text")
    b = stable_chunk_id("a.pdf", 1, 0, "same text")
    assert a == b and len(a) == 64
