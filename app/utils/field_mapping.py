"""
Maps English API schema field names to Hebrew DB/ML column names.

Why: request schemas use English names; preprocessing/training use Hebrew
column names from the MySQL tables.
"""

ENGLISH_TO_HEBREW = {
    "accident_id": "מספר תאונה",
    "accident_severity": "חומרת התאונה",
    "accident_road_condition": "תקינות הדרך",
    "accident_lighting": "תאורה",
    "accident_road_width": "רוחב הכביש",
    "accident_hour": "קוד שעת תאונה",
    "accident_type": "קוד סוג תאונה",
    "accident_city": "קוד יישוב",
    "accident_road_sign": "סימון\\תמרור",
    "accident_day_type": "סוג יום",
    "accident_road_type": "סוג דרך",
    "accident_weather": "מזג אוויר",
    "accident_road_surface": "מצב פני הכביש",
    "accident_speed_limit": "מהירות מותרת",
    "accident_police_unit": "יחידה משטרתית",
    "accident_day_night": "יום/לילה",
    "accident_day_of_week": "יום בשבוע",
    "accident_month": "חודש תאונה",
    "accident_multi_lane_road": "דרך רב מסלולית",
    "accident_single_lane_road": "דרך חד מסלולית",
    "accident_Latitude": "data_converted.Latitude",
    "accident_Longitude": "data_converted.Longitude",
    "accident_object_type": "סוג עצם",
    "accident_object_distance": "מרחק עצם",
    "accident_did_not_cross": "לא חצה",
    "accident_crossing_location": "מקום חציה",
    "accident_crossing_direction": "כיוון חציה",
    "accident_crossing_type": "אופן חציה",
}


def to_hebrew_columns(accident_data: dict) -> dict:
    """Convert an English-keyed accident dict to Hebrew column names."""
    mapped = {}
    for key, value in accident_data.items():
        mapped[ENGLISH_TO_HEBREW.get(key, key)] = value
    return mapped
