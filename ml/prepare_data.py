import json
from ml.train import load_rows, split_rows
from ml.download_data import DATA

def main():
    d1, d2, validation, test = split_rows(load_rows(DATA))

    for name, rows in [("D1", d1), ("D2", d2)]:
        path = DATA.parent / f"{name}.jsonl"
        with path.open("w", encoding="utf-8") as f:
            for text, label in rows:
                f.write(json.dumps({
                    "text": text,
                    "label": label
                }, ensure_ascii=False) + "\n")
        print(f"{name}: {len(rows)} samples")

if __name__ == "__main__":
    main()
