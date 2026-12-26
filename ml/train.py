"""Train a reproducible TF-IDF + Logistic Regression classifier."""
import argparse
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

import numpy as np
import psutil
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from ml.download_data import DATA
from ml.data_validation import validate_dataset
from ml.preprocessing import normalize_text
from ml.tracking import serialize_rows, verify_dvc, save_run

ROOT = Path(__file__).resolve().parents[1]
SEED = 42


def load_rows(path):
    grouped = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line:
            continue
        label, text = line.split("\t", 1)
        if label not in {"ham", "spam"} or not normalize_text(text):
            raise ValueError("Invalid labelled row")
        grouped.setdefault(normalize_text(text), set()).add(label)
    # Remove duplicate normalized messages and conflicting labels before the split.
    return [(text, next(iter(labels))) for text, labels in grouped.items() if len(labels) == 1]


def split_rows(rows):
    train_pool, holdout = train_test_split(
        rows, test_size=0.30, random_state=SEED, stratify=[r[1] for r in rows]
    )
    validation, test = train_test_split(
        holdout, test_size=0.50, random_state=SEED, stratify=[r[1] for r in holdout]
    )
    d1, _ = train_test_split(
        train_pool, train_size=0.80, random_state=SEED, stratify=[r[1] for r in train_pool]
    )
    return d1, train_pool, validation, test


def evaluate(model, rows):
    x, y = zip(*rows)
    predictions = model.predict(list(x))
    return {
        "accuracy": float(accuracy_score(y, predictions)),
        "f1_macro": float(f1_score(y, predictions, average="macro")),
        "precision_spam": float(precision_score(y, predictions, pos_label="spam", zero_division=0)),
        "recall_spam": float(recall_score(y, predictions, pos_label="spam", zero_division=0)),
    }


def git_commit():
    if os.getenv("GITHUB_SHA"):
        return os.environ["GITHUB_SHA"]
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, stderr=subprocess.DEVNULL, text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", default="v1")
    parser.add_argument("--dataset", choices=["D1", "D2"], default="D1")
    parser.add_argument("--c", type=float, default=1.0)
    parser.add_argument("--config", default="C1")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts" / "model.joblib")
    parser.add_argument("--track-mlflow", action="store_true")
    parser.add_argument("--train-file", type=Path)
    args = parser.parse_args()
    if args.c <= 0:
        parser.error("--c must be positive")
    source_dvc_hash = verify_dvc(DATA, DATA.read_bytes())
    rows = load_rows(DATA)
    data_quality = validate_dataset(rows)
    d1, d2, validation, test = split_rows(rows)
    train = d1 if args.dataset == "D1" else d2
    train_path = args.train_file or DATA.parent / f"{args.dataset}.jsonl"
    payload = train_path.read_bytes()
    dvc_hash = verify_dvc(train_path, payload)
    verify_dvc(train_path, serialize_rows(train))
    train = [(row["text"], row["label"])
             for row in map(json.loads, payload.decode("utf-8").splitlines())]
    x, y = zip(*train)
    model = Pipeline([
        ("tfidf", TfidfVectorizer(preprocessor=normalize_text, lowercase=False, ngram_range=(1, 2), sublinear_tf=True)),
        ("classifier", LogisticRegression(C=args.c, max_iter=1000, class_weight="balanced", random_state=SEED)),
    ])
    started = time.perf_counter()
    model.fit(list(x), list(y))
    train_s = time.perf_counter() - started
    model.predict(["Hello, how are you?"])  # warm-up
    proc = psutil.Process()
    rss_before = proc.memory_info().rss
    timings, rss = [], [rss_before]
    for text, _ in test[:100]:
        t = time.perf_counter()
        model.predict_proba([text])
        timings.append((time.perf_counter() - t) * 1000)
        rss.append(proc.memory_info().rss)
    metadata = {
        "model_version": args.version,
        "architecture": "TF-IDF + LogisticRegression",
        "config": args.config,
        "params": {"C": args.c, "ngram_range": [1, 2], "class_weight": "balanced", "random_state": SEED},
        "data_quality": data_quality,
        "dataset_version": args.dataset,
        "dataset_sha256": hashlib.sha256(DATA.read_bytes()).hexdigest(),
        "dvc_hash": dvc_hash,
        "source_dvc_hash": source_dvc_hash,
        "git_commit": git_commit(),
        "mlflow_run_id": None,
        "source": "UCI SMS Spam Collection, DOI 10.24432/C5CC84, CC BY 4.0",
        "language": "English",
        "samples": {"train": len(train), "validation": len(validation), "test": len(test), "deduplicated": len(rows)},
        "metrics": evaluate(model, validation),
        "test_metrics": evaluate(model, test),
        "training_seconds": round(train_s, 4),
        "inference_ms_mean": round(float(np.mean(timings)), 4),
        "inference_ms_p95": round(float(np.percentile(timings, 95)), 4),
        "process_rss_mb": round(max(rss) / (1024 * 1024), 2),
        "inference_rss_delta_mb": round((max(rss) - rss_before) / (1024 * 1024), 2),
    }
    report = save_run(
        model, metadata, args.output, args.track_mlflow
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

