"""Spam prediction API and static browser interface."""
import os
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, StrictStr, field_validator

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "app" / "static"


class PredictionInput(BaseModel):
    text: StrictStr = Field(max_length=2000)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value):
        if not value.strip():
            raise ValueError("Le message ne peut pas être vide.")
        return value


def create_app(model_path=None):
    artifact_path = Path(model_path or os.getenv("MODEL_PATH", ROOT / "artifacts" / "model.joblib"))

    @asynccontextmanager
    async def lifespan(app):
        # Load the project's own trusted artefact once; never load an uploaded pickle.
        app.state.artifact = joblib.load(artifact_path)
        yield

    api = FastAPI(title="SpamGuard AI", version="1.0.0", lifespan=lifespan)

    @api.get("/", include_in_schema=False)
    def home():
        return FileResponse(STATIC / "index.html")

    @api.get("/health")
    def health(request: Request):
        return {"status": "ok", "model_version": request.app.state.artifact["metadata"]["model_version"]}

    @api.get("/model-card")
    def model_card(request: Request):
        return request.app.state.artifact["metadata"]

    @api.post("/predict")
    def predict(payload: PredictionInput, request: Request):
        artifact = request.app.state.artifact
        model = artifact["model"]
        label = str(model.predict([payload.text])[0])
        probs = dict(zip(model.classes_, model.predict_proba([payload.text])[0]))
        return {
            "prediction": label,
            "confidence": round(float(probs[label]), 4),
            "spam_probability": round(float(probs["spam"]), 4),
            "model_version": artifact["metadata"]["model_version"],
        }

    api.mount("/static", StaticFiles(directory=STATIC), name="static")
    return api


app = create_app()
