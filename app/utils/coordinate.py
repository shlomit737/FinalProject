from pyproj import Transformer
from app.exception.validation_exceptions import is_israeli_coordinate_Error

def is_israeli_coordinate(x: float, y: float) -> bool:
    """
    Validates that the coordinates are valid Israeli ITM coordinates.

    Args:
        x (float): Easting (X) coordinate.
        y (float): Northing (Y) coordinate.

    Returns:
        bool: True if the coordinates are valid.

    Raises:
        InvalidIsraeliCoordinateError: If the coordinates are outside the valid
        Israeli ITM coordinate range.
    """
    if not (120000 <= x <= 290000 and 380000 <= y <= 780000):
        raise is_israeli_coordinate_Error("Invalid format of coordinates.")

    return True


def convert_itm_to_wgs84(x: float, y: float) -> tuple[float, float]:
    """
    Converts Israeli Transverse Mercator (ITM) coordinates (EPSG:2039)
    to WGS84 latitude and longitude coordinates (EPSG:4326).

    Args:
        x (float): Easting (X) coordinate in ITM.
        y (float): Northing (Y) coordinate in ITM.

    Returns:
        tuple[float, float]:
            (latitude, longitude)
    """

    transformer = Transformer.from_crs(
        "EPSG:2039",
        "EPSG:4326",
        always_xy=True
    )

    longitude, latitude = transformer.transform(x, y)

    return latitude, longitude