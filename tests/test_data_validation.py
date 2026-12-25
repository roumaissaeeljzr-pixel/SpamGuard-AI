import pytest
from ml.data_validation import validate_dataset


def test_valid_dataset():
    result = validate_dataset([
        ("Hello", "ham"),
        ("Win a prize", "spam"),
        ("Hi", "ham"),
    ])
    assert result["total"] == 3
    assert result["class_counts"] == {"ham": 2, "spam": 1}
    assert result["min_length"] == 2
    assert result["max_length"] == 11
    assert result["mean_length"] == 6


@pytest.mark.parametrize("rows, message", [
    ([], "Empty dataset"),
    ([("Hello", "other")], "Invalid label"),
    ([(" ", "ham")], "Empty message"),
    ([("Hello", "ham"), (" HELLO ", "spam")], "Duplicate message"),
    ([("Hello", "ham")], "Both classes"),
    ([("Win", "spam")], "Both classes"),
])
def test_invalid_dataset(rows, message):
    with pytest.raises(ValueError, match=message):
        validate_dataset(rows)
