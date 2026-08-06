from pydantic import BaseModel
from typing import Optional


class predictionRequest(BaseModel):
    accident_id: int
    accident_road_condition: str
    accident_lighting: str
    accident_road_width: str
    accident_hour: int
    accident_type: str
    accident_city: str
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
    accident_Latitude: float
    accident_Longitude: float
    accident_object_type: Optional[str] = None
    accident_object_distance: Optional[str] = None
    accident_did_not_cross: Optional[str] = None
    accident_crossing_location: Optional[str] = None
    accident_crossing_direction: Optional[str] = None
    accident_crossing_type: Optional[str] = None


class SavePredictionRequest(BaseModel):
    accident: predictionRequest
    actual_severity: str
    prediction_result: str
    confidence: float
