from typing import List, Type

from sqlalchemy.orm import Session
from app.model.Prediction import Prediction

class PredictionsRepository:

    def __init__(self, session: Session) -> None:
        """Create a PredictionRepository bound to the session"""
        self.session = session

    def save(self, prediction: Prediction) -> Prediction:
        """
        Add a prediction to the database.

        The given Prediction instance becomes managed by the session and,
        after commit, is synchronized with the corresponding database row.

        Args:
            prediction: The Prediction object to add to the database.

        Returns:
            The same Prediction object, now stored to the database.
        """
        self.session.add(prediction)
        self.session.commit()
        return prediction

    def get_all(self) -> list[Type[Prediction]]:
        """Returns A list of all the Predictions in the database"""
        return (
            self.session.query(Prediction)
            .all()
        )