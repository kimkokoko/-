from app.services.parser.chunker import chunk_text


def test_chunk_text_splits_by_size():
    text = "a" * 2500
    chunks = chunk_text(text, chunk_size=1000)
    assert len(chunks) == 3
    assert len(chunks[0]) == 1000


def test_chunk_text_empty():
    assert chunk_text("   ") == []
