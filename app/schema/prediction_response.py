from pydantic import BaseModel, ConfigDict
from datetime import datetime


class trainPredictionModelResponse(BaseModel):
    auc_cb: float
    accuracy: float
    report: str


class predictAccidentResponse(BaseModel):
    prediction: str
    confidence: float


class savePrediction(BaseModel):
    prediction_id: int
    accident_id: int
    predicted_severity: str
    prediction_probability: float
    actual_severity: str
    prediction_date: datetime

    model_config = ConfigDict(from_attributes=True)


class getPredictionHistory(BaseModel):
    predictions: list[savePrediction]
    confusion_matrix: list[list[int]]


class AccidentSchema(BaseModel):
    accident_id: int
    accident_severity: str
    accident_road_condition: str
    accident_lighting: str
    accident_road_width: str
    accident_hour: int
    accident_type: int | str
    accident_city: int | str
    accident_road_sign: str
    accident_day_type: str
    accident_road_type: str
    accident_weather: str
    accident_road_surface: str
    accident_speed_limit: int
    accident_police_unit: str
    accident_day_night: str
    accident_day_of_week: str
    accident_month: int
    accident_multi_lane_road: str
    accident_single_lane_road: str
    accident_Latitude: float | None = None
    accident_Longitude: float | None = None

    model_config = ConfigDict(from_attributes=True)


class ObjectAccidentSchema(BaseModel):
    accident_id: int
    accident_object_type: str
    accident_object_distance: str

    model_config = ConfigDict(from_attributes=True)


class PedestrianAccidentSchema(BaseModel):
    accident_id: int
    accident_did_not_cross: str
    accident_crossing_location: str
    accident_crossing_direction: str
    accident_crossing_type: str

    model_config = ConfigDict(from_attributes=True)


class getDashboardDataResponse(BaseModel):
    accidents: list[AccidentSchema]
    object_accidents: list[ObjectAccidentSchema]
    pedestrian_accidents: list[PedestrianAccidentSchema]


class FeatureImportanceItem(BaseModel):
    feature: str
    importance: float


class MetricsResponse(BaseModel):
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    auc: float
    report: str
    confusion_matrix: list[list[int]]
    confusion_matrix_labels: list[str]
    class_distribution: dict[str, int]
    roc_curves: list[dict]
    pr_curves: list[dict]


class FeatureImportanceResponse(BaseModel):
    features: list[FeatureImportanceItem]


class ConfusionMatrixResponse(BaseModel):
    labels: list[str]
    matrix: list[list[int]]
    source: str


class ModelInfoResponse(BaseModel):
    ready: bool
    loaded_from_disk: bool | None = None
    model_path: str | None = None
    model_type: str | None = None
    classes: list[str] | None = None
    feature_count: int | None = None
    train_samples: int | None = None
    test_samples: int | None = None
    hyperparameters: dict | None = None


class AccidentTypeSchema(BaseModel):
    accidents_type_id: int
    accidents_type: str


class CitySchema(BaseModel):
    city_id: int
    city_name: str


class HourSchema(BaseModel):
    accident_time_code: int
    accidents_time: str

class LookupDataResponse(BaseModel):
    accident_types: list[AccidentTypeSchema]
    cities: list[CitySchema]
    hours: list[HourSchema]


