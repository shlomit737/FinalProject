from catboost import CatBoostClassifier
import pandas as pd


def predict(model: CatBoostClassifier, X: pd.DataFrame) -> tuple[str, float]:
    """
    Predicts the accident severity and its confidence score.

    Args:
        model (CatBoostClassifier):
            A trained CatBoost model.

        X (pd.DataFrame):
            A preprocessed accident sample.

    Returns:
        tuple[str, float]:
            A tuple containing:
                - The predicted accident severity.
                - The prediction confidence (highest probability).
    """
    # Predict the accident severity
    prediction = model.predict(X)[0]

    # Predict the probability for each accident severity class
    probabilities = model.predict_proba(X)[0]

    # Select the highest probability as the model confidence score
    confidence = max(probabilities)
    
    return prediction, confidence