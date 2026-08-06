import numpy as np
from sqlalchemy.orm import Session
from app.repositories.accident_repository import accidentsRepository
from app.repositories.object_accident_repository import objectAccidentsRepository
from app.repositories.pedestrian_accident_repository import pedestrianAccidentsRepository
from app.repositories.prediction_repository import PredictionsRepository
from app.repositories.accidents_types_repository import AccidentsTypesRepository
from app.repositories.hours_repository import HoursRepository
from app.repositories.cities_repository import CitiesRepository
import pandas as pd
from app.ml.preprocessing import preprocess, preprocess_prediction
from app.ml.trainer import train_model
from app.ml.predictor import predict
from app.ml import model_store
from app.exception.exceptions import isTrained, missingValues, inValidValue, DataNotFoundError
from app.utils.coordinate import is_israeli_coordinate, convert_itm_to_wgs84
from app.utils.field_mapping import to_hebrew_columns
from app.model.Accident import Accident
from app.model.Prediction import Prediction
from app.model.object_accident import object_Accident
from app.model.pedestrian_accident import pedestrian_Accident
from sklearn.metrics import confusion_matrix


class PredictionService:

    def __init__(self, session: Session):
        """
        Create a PredictionService instance.

        The service is initialized with a database session that is used to perform
        Prediction-related operations. The ML model is read from the shared cache
        (loaded at startup or after /train).

        Args:
            session: The SQLAlchemy session used by the service.
        """
        self.model = model_store.get_model()
        self.Predictions_repository = PredictionsRepository(session)
        self.accidents_repository = accidentsRepository(session)
        self.object_accidents_repository = objectAccidentsRepository(session)
        self.pedestrian_accident_repository = pedestrianAccidentsRepository(session)
        self.accidents_types_repository = AccidentsTypesRepository(session)
        self.cities_repository = CitiesRepository(session)
        self.hours_repository = HoursRepository(session)

    def train_prediction_model(self) -> tuple[float, float, str]:
        """
        Trains the accident prediction model using the accident data stored in the database.

        The function retrieves the accident datasets from the repositories,
        converts them into pandas DataFrames, preprocesses the data,
        trains the CatBoost model and stores it in the shared model cache.

        Returns:
            tuple[float, float, str]:
                A tuple containing:
                    - The weighted multiclass AUC score.
                    - The model accuracy.
                    - The classification report.
        """
        # Brings the accident datasets from the repositories
        accidents_raw = pd.DataFrame(
            [accident.to_dict() for accident in self.accidents_repository.get_all()]
        )
        object_accidents = pd.DataFrame(
            [object_accident.to_dict() for object_accident in self.object_accidents_repository.get_all()]
        )
        pedestrian_accidents = pd.DataFrame(
            [pedestrian_accident.to_dict() for pedestrian_accident in self.pedestrian_accident_repository.get_all()]
        )
        # Preprocess the datasets and prepare them for model training
        X, y = preprocess(accidents_raw, object_accidents, pedestrian_accidents)
        # Train the CatBoost model and calculate its evaluation metrics
        cb_model, auc_cb, accuracy, report = train_model(X, y)
        # Store the trained model for future predictions (shared cache)
        self.model = cb_model
        model_store.set_model(cb_model)

        return auc_cb, accuracy, report

    def predict_accident(self, accident_data: dict) -> tuple[str, float]:
        """
        Predicts the severity of a new accident.

        The function validates the input data, verifies and converts the accident
        coordinates, preprocesses the accident data, and uses the trained
        machine learning model to predict the accident severity and its confidence score.

        Args:
            accident_data (dict):
                A dictionary containing the accident information required for prediction
                (English API field names).

        Returns:
            tuple[str, float]:
                A tuple containing:
                    - The predicted accident severity.
                    - The prediction confidence score.
        """
        # Prefer shared cache (survives across requests)
        self.model = model_store.get_model()
        if self.model is None:
            raise isTrained("The model has not been trained")

        optional_fields = {
            "accident_object_type",
            "accident_object_distance",
            "accident_did_not_cross",
            "accident_crossing_location",
            "accident_crossing_direction",
            "accident_crossing_type"
        }

        if (not accident_data or any(
            value is None for key, value in accident_data.items()
            if key not in optional_fields
        )):
            raise missingValues("There are one or more missing required values.")

        lon = accident_data.get("accident_Longitude")
        lat = accident_data.get("accident_Latitude")

        # Validate that the provided coordinates are valid Israeli ITM coordinates
        is_israeli_coordinate(lon, lat)

        # Convert the coordinates from ITM to WGS84
        data_converted_Latitude, data_converted_Longitude = convert_itm_to_wgs84(lon, lat)

        # Keep English keys for save path; build Hebrew-keyed row for ML
        accident_data = dict(accident_data)
        accident_data["accident_Latitude"] = data_converted_Latitude
        accident_data["accident_Longitude"] = data_converted_Longitude

        hebrew_row = to_hebrew_columns(accident_data)
        df = preprocess_prediction(pd.DataFrame([hebrew_row]))

        prediction, confidence = predict(self.model, df)
        # CatBoost may return numpy types
        return str(prediction), float(confidence)

    def save_prediction(self, accident_data: dict, prediction_result: str, actual_severity: str, confidence: float) \
            -> Prediction:
        """
        Saves a predicted accident and its prediction details to the database.

        Expects English API field names (same as POST /predict body).
        """
        severity_values = ["קלה", "קשה", "קטלנית"]
        if actual_severity not in severity_values or prediction_result not in severity_values:
            raise inValidValue("invalid value")

        if confidence < 0 or confidence > 1:
            raise inValidValue("confidence should be between 0 to 1")

        # Create the accident model using English schema keys
        accident_model = Accident(
            accident_id=accident_data.get("accident_id"),
            accident_severity=actual_severity,
            accident_road_condition=accident_data.get("accident_road_condition"),
            accident_lighting=accident_data.get("accident_lighting"),
            accident_road_width=accident_data.get("accident_road_width"),
            accident_hour=accident_data.get("accident_hour"),
            accident_type=accident_data.get("accident_type"),
            accident_city=accident_data.get("accident_city"),
            accident_road_sign=accident_data.get("accident_road_sign"),
            accident_day_type=accident_data.get("accident_day_type"),
            accident_road_type=accident_data.get("accident_road_type"),
            accident_weather=accident_data.get("accident_weather"),
            accident_road_surface=accident_data.get("accident_road_surface"),
            accident_speed_limit=accident_data.get("accident_speed_limit"),
            accident_police_unit=accident_data.get("accident_police_unit"),
            accident_day_night=accident_data.get("accident_day_night"),
            accident_day_of_week=accident_data.get("accident_day_of_week"),
            accident_month=accident_data.get("accident_month"),
            accident_multi_lane_road=accident_data.get("accident_multi_lane_road"),
            accident_single_lane_road=accident_data.get("accident_single_lane_road"),
            accident_Latitude=accident_data.get("accident_Latitude"),
            accident_Longitude=accident_data.get("accident_Longitude")
        )
        new_accident = self.accidents_repository.save(accident_model)

        if all(
            accident_data.get(field) is not None
            for field in ("accident_object_type", "accident_object_distance")
        ):
            object_Accident_model = object_Accident(
                accident_id=new_accident.accident_id,
                accident_object_type=accident_data.get("accident_object_type"),
                accident_object_distance=accident_data.get("accident_object_distance")
            )
            self.object_accidents_repository.save(object_Accident_model)

        if all(
            accident_data.get(field) is not None
            for field in (
                "accident_did_not_cross",
                "accident_crossing_location",
                "accident_crossing_direction",
                "accident_crossing_type",
            )
        ):
            pedestrian_Accident_model = pedestrian_Accident(
                accident_id=new_accident.accident_id,
                accident_did_not_cross=accident_data.get("accident_did_not_cross"),
                accident_crossing_location=accident_data.get("accident_crossing_location"),
                accident_crossing_direction=accident_data.get("accident_crossing_direction"),
                accident_crossing_type=accident_data.get("accident_crossing_type")
            )
            self.pedestrian_accident_repository.save(pedestrian_Accident_model)

        prediction_model = Prediction(
            accident_id=new_accident.accident_id,
            predicted_severity=prediction_result,
            prediction_probability=confidence,
            actual_severity=actual_severity
        )
        new_prediction = self.Predictions_repository.save(prediction_model)

        return new_prediction

    def get_prediction_history(self) -> tuple[list[Prediction], np.ndarray]:
        """
        Retrieves the prediction history and generates a confusion matrix.
        """
        predictions = self.Predictions_repository.get_all()
        if not predictions:
            raise DataNotFoundError("there are no predictions yet")

        y_true = [prediction.actual_severity for prediction in predictions]
        y_pred = [prediction.predicted_severity for prediction in predictions]
        confusion = confusion_matrix(y_true, y_pred, labels=["קלה", "קשה", "קטלנית"])

        return predictions, confusion

    def get_dashboard_data(self) -> tuple[list[Accident], list[object_Accident], list[pedestrian_Accident]]:
        """
        Retrieves the data required for the dashboard.
        """
        accidents_raw = self.accidents_repository.get_all()
        object_accidents = self.object_accidents_repository.get_all()
        pedestrian_accidents = self.pedestrian_accident_repository.get_all()

        return accidents_raw, object_accidents, pedestrian_accidents


    def get_lookup_data(self) -> dict:
        return {
            "accident_types": [
                item.to_dict()
                for item in self.accidents_types_repository.get_all()
            ],
            "cities": [
                item.to_dict()
                for item in self.cities_repository.get_all()
            ],
            "hours": [
                item.to_dict()
                for item in self.hours_repository.get_all()
            ],
        }