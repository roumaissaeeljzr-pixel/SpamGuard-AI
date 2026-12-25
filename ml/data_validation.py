from ml.preprocessing import normalize_text


def validate_dataset(rows):
    if not rows:
        raise ValueError("Empty dataset")

    counts = {"ham": 0, "spam": 0}
    seen = set()
    min_length = None
    max_length = 0
    total_length = 0

    for text, label in rows:
        if label not in counts:
            raise ValueError("Invalid label")

        cleaned = normalize_text(text)
        if not cleaned:
            raise ValueError("Empty message")

        if cleaned in seen:
            raise ValueError("Duplicate message")

        seen.add(cleaned)
        counts[label] += 1
        size = len(cleaned)
        total_length += size

        if min_length is None or size < min_length:
            min_length = size

        if size > max_length:
            max_length = size

    if counts["spam"] == 0 or counts["ham"] == 0:
        raise ValueError("Both classes are required")

    return {
        "total": len(rows),
        "class_counts": counts,
        "min_length": min_length,
        "max_length": max_length,
        "mean_length": total_length / len(rows),
    }
