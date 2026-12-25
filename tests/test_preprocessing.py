from ml.preprocessing import normalize_text


def test_normalize_case_and_whitespace():
    assert normalize_text("  WIN\tA    PRIZE\n") == "win a prize"


def test_normalize_empty():
    assert normalize_text(" \n ") == ""


def test_normalize_preserves_punctuation():
    assert normalize_text("Hello! Prize?") == "hello! prize?"
