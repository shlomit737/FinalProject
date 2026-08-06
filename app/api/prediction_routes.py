from fastapi import APIRouter, HTTPException
from app.db.session import make_session
from app.services.prediction_service import PredictionService
from app.ml import model_store
from app.exception.exceptions import isTrained, missingValues, inValidValue, DataNotFoundError
from app.exception.validations_exceptions import is_israeli_coordinate_Error
from app.schema.prediction_response import (
    trainPredictionModelResponse,
    predictAccidentResponse,
    savePrediction,
    getPredictionHistory,
    getDashboardDataResponse,
    MetricsResponse,
    FeatureImportanceResponse,
    FeatureImportanceItem,
    ConfusionMatrixResponse,
    ModelInfoResponse,
    LookupDataResponse
)
from app.schema.prediction_request import predictionRequest, SavePredictionRequest

router = APIRouter()


def _http_from_domain(exc: Exception) -> HTTPException:
    if isinstance(exc, isTrained):
        return HTTPException(status_code=503, detail=str(exc) or "Model not trained")
    if isinstance(exc, missingValues):
        return HTTPException(status_code=400, detail=str(exc) or "Missing values")
    if isinstance(exc, inValidValue):
        return HTTPException(status_code=400, detail=str(exc) or "Invalid value")
    if isinstance(exc, is_israeli_coordinate_Error):
        return HTTPException(status_code=400, detail=str(exc) or "Invalid coordinates")
    if isinstance(exc, DataNotFoundError):
        return HTTPException(status_code=404, detail=str(exc) or "Not found")

    message = str(exc)
    # Why: raw SQLAlchemy/pymysql text is hard to act on in the dashboard.
    if "Access denied" in message or "(1045," in message:
        return HTTPException(
            status_code=503,
            detail=(
                "MySQL login failed (Access denied). "
                "Update user/password in config.ini, confirm the database exists, "
                "then restart: python main.py"
            ),
        )
    if "Can't connect" in message or "Connection refused" in message:
        return HTTPException(
            status_code=503,
            detail="Cannot connect to MySQL. Start the MySQL service and check host/port in config.ini.",
        )
    return HTTPException(status_code=500, detail=message)


@router.post("/train", response_model=trainPredictionModelResponse)
def train_prediction_model():
    """
        Trains the accident prediction model.

        The endpoint creates a database session, initializes the prediction
        service, trains the machine learning model using the accident data
        stored in the database, and returns the model evaluation metrics.

        Returns:
            TrainPredictionModelResponse:
                An object containing:
                    - The weighted multiclass AUC score.
                    - The model accuracy.
                    - The classification report.
        """
    session = make_session()
    try:
        service = PredictionService(session)
        auc, accuracy, report = service.train_prediction_model()
        return trainPredictionModelResponse(
            auc_cb=auc,
            accuracy=accuracy,
            report=report
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise _http_from_domain(exc) from exc
    finally:
        session.close()


@router.post("/predict", response_model=predictAccidentResponse)
def predict_accident(accident_data: predictionRequest):
    """
        Predicts the severity of a new accident.
        """
    session = make_session()
    try:
        service = PredictionService(session)
        prediction, confidence = service.predict_accident(accident_data.model_dump())
        return predictAccidentResponse(
            prediction=prediction,
            confidence=confidence
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise _http_from_domain(exc) from exc
    finally:
        session.close()


@router.post("/save", response_model=savePrediction)
def save_prediction(prediction_data: SavePredictionRequest):
    """
        Saves a predicted accident and its prediction details.
        """
    session = make_session()
    try:
        service = PredictionService(session)
        new_prediction = service.save_prediction(
            accident_data=prediction_data.accident.model_dump(),
            prediction_result=prediction_data.prediction_result,
            actual_severity=prediction_data.actual_severity,
            confidence=prediction_data.confidence
        )
        return savePrediction(
            prediction_id=new_prediction.prediction_id,
            accident_id=new_prediction.accident_id,
            predicted_severity=new_prediction.predicted_severity,
            prediction_probability=new_prediction.prediction_probability,
            actual_severity=new_prediction.actual_severity,
            prediction_date=new_prediction.prediction_date
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise _http_from_domain(exc) from exc
    finally:
        session.close()


@router.get("/history", response_model=getPredictionHistory)
def get_prediction_history():
    """
        Retrieves the prediction history and confusion matrix.
        """
    session = make_session()
    try:
        service = PredictionService(session)
        predictions, confusion = service.get_prediction_history()
        return getPredictionHistory(
            predictions=predictions,
            confusion_matrix=confusion.tolist()
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise _http_from_domain(exc) from exc
    finally:
        session.close()


@router.get("/dashboard", response_model=getDashboardDataResponse)
def get_dashboard_data():
    """
        Retrieves the data required for the dashboard.
        """
    session = make_session()
    try:
        service = PredictionService(session)
        accidents_raw, object_accidents, pedestrian_accidents = service.get_dashboard_data()
        return getDashboardDataResponse(
            accidents=accidents_raw,
            object_accidents=object_accidents,
            pedestrian_accidents=pedestrian_accidents
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise _http_from_domain(exc) from exc
    finally:
        session.close()


@router.get("/metrics", response_model=MetricsResponse)
def get_metrics():
    """
    Returns structured evaluation metrics from the last training run.

    Why: assignment requires Accuracy / Precision / Recall / F1 / AUC and
    curve data for dashboard charts. Existing /train only returns auc_cb,
    accuracy, and a text report — this endpoint exposes the full cache.
    """
    metrics = model_store.get_metrics()
    if not metrics:
        raise HTTPException(
            status_code=404,
            detail="No metrics available. Train the model first (POST /train).",
        )
    return MetricsResponse(**metrics)


@router.get("/feature-importance", response_model=FeatureImportanceResponse)
def get_feature_importance():
    """Feature importance from the last trained CatBoost model (for Plotly charts)."""
    rows = model_store.get_feature_importance()
    if not rows:
        raise HTTPException(
            status_code=404,
            detail="No feature importance available. Train the model first (POST /train).",
        )
    return FeatureImportanceResponse(
        features=[FeatureImportanceItem(**row) for row in rows]
    )


@router.get("/confusion-matrix", response_model=ConfusionMatrixResponse)
def get_confusion_matrix():
    """
    Hold-out confusion matrix from the last training run.
    Falls back to history-based matrix if train metrics are unavailable.
    """
    metrics = model_store.get_metrics()
    if metrics and metrics.get("confusion_matrix") is not None:
        return ConfusionMatrixResponse(
            labels=metrics.get("confusion_matrix_labels", ["קלה", "קשה", "קטלנית"]),
            matrix=metrics["confusion_matrix"],
            source="train_holdout",
        )

    session = make_session()
    try:
        service = PredictionService(session)
        _, confusion = service.get_prediction_history()
        return ConfusionMatrixResponse(
            labels=["קלה", "קשה", "קטלנית"],
            matrix=confusion.tolist(),
            source="prediction_history",
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise _http_from_domain(exc) from exc
    finally:
        session.close()


@router.get("/model-info", response_model=ModelInfoResponse)
def get_model_info():
    """Model readiness and metadata for the Model Information page."""
    info = model_store.get_model_info() or {}
    return ModelInfoResponse(
        ready=model_store.is_model_ready(),
        loaded_from_disk=info.get("loaded_from_disk"),
        model_path=info.get("model_path"),
        model_type=info.get("model_type"),
        classes=info.get("classes"),
        feature_count=info.get("feature_count"),
        train_samples=info.get("train_samples"),
        test_samples=info.get("test_samples"),
        hyperparameters=info.get("hyperparameters"),
    )

@router.get("/lookup-data", response_model=LookupDataResponse)
def get_lookup_data():
    session = make_session()

    try:
        service = PredictionService(session)
        return service.get_lookup_data()
    finally:
        session.close()
