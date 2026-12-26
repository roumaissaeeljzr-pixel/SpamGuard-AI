"""Dataset integrity checks and experiment tracking."""
import hashlib
import json
from contextlib import nullcontext

import joblib
import yaml


def serialize_rows(rows):
    return "".join(
        json.dumps({"text": text, "label": label},
                   ensure_ascii=False) + "\n"
        for text, label in rows
    ).encode("utf-8")


def verify_dvc(path, content):
    pointer = path.with_name(path.name + ".dvc")
    entry = yaml.safe_load(
        pointer.read_text(encoding="utf-8")
    )["outs"][0]
    digest = hashlib.md5(
        content, usedforsecurity=False
    ).hexdigest()

    if (entry["md5"] != digest
            or entry["size"] != len(content)
            or entry["path"] != path.name):
        raise ValueError("DVC dataset integrity check failed")

    return digest


def save_run(model, metadata, output, track=False):
    context = nullcontext()

    if track:
        import mlflow
        mlflow.set_experiment("SpamGuard AI")
        context = mlflow.start_run(
            run_name=f"{metadata['model_version']}-{metadata['dataset_version']}-{metadata['config']}"
        )

    with context as run:
        if run is not None:
            metadata["mlflow_run_id"] = run.info.run_id

        output.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(
            {"model": model, "metadata": metadata},
            output, compress=3
        )

        report = {
            **metadata,
            "artifact_bytes": output.stat().st_size
        }

        report_path = output.with_suffix(".json")
        report_path.write_text(
            json.dumps(report, indent=2), encoding="utf-8"
        )

        if run is not None:
            mlflow.log_params({
                "model_version": metadata["model_version"],
                "dataset_version": metadata["dataset_version"],
                "config": metadata["config"],
                "architecture": metadata["architecture"],
                "C": metadata["params"]["C"],
                "random_state": metadata["params"]["random_state"],
                "train_samples": metadata["samples"]["train"],
                "validation_samples": metadata["samples"]["validation"],
                "test_samples": metadata["samples"]["test"],
            })

            mlflow.log_metrics({
                **{f"val_{k}": v for k, v in metadata["metrics"].items()},
                **{f"test_{k}": v for k, v in metadata["test_metrics"].items()},
                "training_seconds": metadata["training_seconds"],
                "inference_ms_mean": metadata["inference_ms_mean"],
                "inference_ms_p95": metadata["inference_ms_p95"],
                "process_rss_mb": metadata["process_rss_mb"],
                "artifact_bytes": report["artifact_bytes"],
            })

            mlflow.set_tags({
                "dvc_hash": metadata["dvc_hash"],
                "dataset_sha256": metadata["dataset_sha256"],
                "git_commit": metadata["git_commit"] or "unknown",
            })

            mlflow.log_artifact(str(output))
            mlflow.log_artifact(str(report_path))

    return report
