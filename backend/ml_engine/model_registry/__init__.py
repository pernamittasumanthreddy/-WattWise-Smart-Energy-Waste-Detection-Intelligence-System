from pathlib import Path

import joblib
from django.conf import settings


def save_model_artifact(artifact, filename: str) -> str:
    models_dir = Path(getattr(settings, "ML_MODELS_DIR", Path(__file__).resolve().parent.parent.parent / "ml_artifacts"))
    models_dir.mkdir(parents=True, exist_ok=True)
    path = models_dir / filename
    joblib.dump(artifact, path)
    return str(path)


def load_model_artifact(path: str):
    p = Path(path)
    if not p.exists():
        return None
    return joblib.load(p)
