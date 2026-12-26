import json
import shutil
import sys

import mlflow
import pytest

from ml import train, prepare_data
from ml.tracking import verify_dvc


def test_dvc_integrity():
    data = train.DATA
    assert len(verify_dvc(data, data.read_bytes())) == 32
    with pytest.raises(ValueError):
        verify_dvc(data, b"modified dataset")


def test_prepare_data(tmp_path, monkeypatch):
    source = tmp_path / "SMSSpamCollection"
    shutil.copyfile(train.DATA, source)
    monkeypatch.setattr(prepare_data, "DATA", source)
    prepare_data.main()

    for name, size in [("D1", 2888), ("D2", 3611)]:
        path = tmp_path / f"{name}.jsonl"
        assert len(path.read_text().splitlines()) == size
        verify_dvc(
            train.DATA.parent / path.name,
            path.read_bytes()
        )


@pytest.mark.parametrize("tracked", [False, True])
def test_training(tmp_path, monkeypatch, tracked):
    output = tmp_path / "model.joblib"
    args = [
        "train", "--version", "v2",
        "--dataset", "D2", "--output", str(output)
    ]

    previous = mlflow.get_tracking_uri()
    monkeypatch.chdir(tmp_path)

    if tracked:
        mlflow.set_tracking_uri(
            f"sqlite:///{tmp_path / 'tracking.db'}"
        )
        args.append("--track-mlflow")

    monkeypatch.setattr(sys, "argv", args)

    try:
        train.main()
        report = json.loads(
            output.with_suffix(".json").read_text()
        )
        assert output.exists()
        assert report["dataset_version"] == "D2"
        assert report["dvc_hash"] == "ba3f90adb87ff568f0b50317b2a2885b"

        if tracked:
            run = mlflow.get_run(report["mlflow_run_id"])
            assert run.info.status == "FINISHED"
        else:
            assert report["mlflow_run_id"] is None
    finally:
        mlflow.set_tracking_uri(previous)
