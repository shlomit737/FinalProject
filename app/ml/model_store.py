"""
In-memory cache for the trained CatBoost model and last evaluation metrics.

Why: assignment requires loading the model once (not retraining every request)
and exposing metrics/visualizations without changing existing route contracts.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from catboost import CatBoostClassifier

MODEL_PATH = Path("accident_model.cbm")

_model: Optional[CatBoostClassifier] = None
_metrics: Optional[dict[str, Any]] = None
_feature_importance: Optional[list[dict[str, Any]]] = None
_model_info: Optional[dict[str, Any]] = None


def get_model() -> Optional[CatBoostClassifier]:
    return _model


def set_model(model: CatBoostClassifier) -> None:
    global _model
    _model = model


def get_metrics() -> Optional[dict[str, Any]]:
    return _metrics


def set_metrics(metrics: dict[str, Any]) -> None:
    global _metrics
    _metrics = metrics


def get_feature_importance() -> Optional[list[dict[str, Any]]]:
    return _feature_importance


def set_feature_importance(rows: list[dict[str, Any]]) -> None:
    global _feature_importance
    _feature_importance = rows


def get_model_info() -> Optional[dict[str, Any]]:
    return _model_info


def set_model_info(info: dict[str, Any]) -> None:
    global _model_info
    _model_info = info


def is_model_ready() -> bool:
    return _model is not None


def load_model_from_disk(path: Path | str = MODEL_PATH) -> bool:
    """Load a previously saved .cbm file into the cache. Returns True if loaded."""
    global _model
    model_path = Path(path)
    if not model_path.exists():
        return False
    model = CatBoostClassifier()
    model.load_model(str(model_path))
    _model = model
    set_model_info(
        {
            "loaded_from_disk": True,
            "model_path": str(model_path.resolve()),
            "model_type": "CatBoostClassifier",
            "classes": [str(c) for c in list(model.classes_)],
            "feature_count": int(model.feature_count_) if hasattr(model, "feature_count_") else None,
        }
    )
    return True
