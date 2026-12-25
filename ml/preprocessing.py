"""Text normalization shared by training and inference."""
import re


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold()).strip()
