class isTrained(Exception):
    """Raised when a prediction is requested but no model is loaded."""


class missingValues(Exception):
    """Raised when required prediction fields are missing."""


class inValidValue(Exception):
    """Raised when a provided value fails domain validation."""


class DataNotFoundError(Exception):
    """Raised when expected records are not found."""
