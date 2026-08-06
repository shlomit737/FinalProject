import pandas as pd


DROPPED_COLUMNS = [
    "כביש 1",
    "כביש 2",
    "צומת לא עירוני",
    "רחוב 1",
    "רחוב 2",
    "KM",
    "data_converted.Latitude",
    "data_converted.Longitude",
]


def preprocess(accidents_raw: pd.DataFrame, accidents_with_objects: pd.DataFrame, pedestrian_accidents: pd.DataFrame) -> \
                tuple[pd.DataFrame, pd.Series]:
    """
    Preprocesses the accident datasets for machine learning.

    The function merges the main accident table with the pedestrian and
    object tables, fills missing values, removes unnecessary columns,
    separates the target variable from the features, and removes the
    accident identifier.

    Args:
        accidents_raw (pd.DataFrame):
            The main accident dataset.

        accidents_with_objects (pd.DataFrame):
            Dataset containing information about objects involved in accidents.

        pedestrian_accidents (pd.DataFrame):
            Dataset containing information about pedestrians involved in accidents.

    Returns:
        tuple[pd.DataFrame, pd.Series]:
            A tuple containing:
                - X: The processed feature dataset.
                - y: The target variable ("חומרת התאונה").
    """
    # DataFrames Merging
    df = accidents_raw
    df = df.merge(pedestrian_accidents, on="מספר תאונה", how="left")
    df = df.merge(accidents_with_objects, on="מספר תאונה", how="left")

    # Handling missing values
    df["אופן חציה"] = df["אופן חציה"].fillna("אין הולך רגל")
    df["כיוון חציה"] = df["כיוון חציה"].fillna("אין הולך רגל")
    df["לא חצה"] = df["לא חצה"].fillna("אין הולך רגל")
    df["מקום חציה"] = df["מקום חציה"].fillna("אין הולך רגל")

    df["מרחק עצם"] = df["מרחק עצם"].fillna("אין עצם")
    df["סוג עצם"] = df["סוג עצם"].fillna("אין עצם")

    # Dropping missing values / unused geo columns
    existing_drop = [col for col in DROPPED_COLUMNS if col in df.columns]
    df = df.drop(existing_drop, axis=1)

    # Separate the target variable from the feature variables
    X = df.drop("חומרת התאונה", axis=1)
    Y = df["חומרת התאונה"]

    # Removes the accident identifier column
    X = X.drop("מספר תאונה", axis=1)

    return X, Y


def preprocess_prediction(accidents_raw: pd.DataFrame) -> pd.DataFrame:
    """
    Align a single prediction row with the training feature schema.

    Why: predict must use the same Hebrew columns / drops as training,
    otherwise CatBoost feature names will not match.
    """
    df = accidents_raw.copy()

    # Handle missing pedestrian values
    if "אופן חציה" not in df.columns:
        df["אופן חציה"] = None
    if "כיוון חציה" not in df.columns:
        df["כיוון חציה"] = None
    if "לא חצה" not in df.columns:
        df["לא חצה"] = None
    if "מקום חציה" not in df.columns:
        df["מקום חציה"] = None
    if "מרחק עצם" not in df.columns:
        df["מרחק עצם"] = None
    if "סוג עצם" not in df.columns:
        df["סוג עצם"] = None

    df["אופן חציה"] = df["אופן חציה"].fillna("אין הולך רגל")
    df["כיוון חציה"] = df["כיוון חציה"].fillna("אין הולך רגל")
    df["לא חצה"] = df["לא חצה"].fillna("אין הולך רגל")
    df["מקום חציה"] = df["מקום חציה"].fillna("אין הולך רגל")

    # Handle missing object values
    df["מרחק עצם"] = df["מרחק עצם"].fillna("אין עצם")
    df["סוג עצם"] = df["סוג עצם"].fillna("אין עצם")

    existing_drop = [col for col in DROPPED_COLUMNS if col in df.columns]
    if existing_drop:
        df = df.drop(existing_drop, axis=1)

    if "חומרת התאונה" in df.columns:
        df = df.drop(columns=["חומרת התאונה"])

    if "מספר תאונה" in df.columns:
        df = df.drop(columns=["מספר תאונה"])

    return df
