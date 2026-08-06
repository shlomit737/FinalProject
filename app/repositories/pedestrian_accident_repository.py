from sqlalchemy.orm import Session
from app.model.pedestrian_accident import pedestrian_Accident

class pedestrianAccidentsRepository:

    def __init__(self, session: Session) -> None:
        """Create a pedestrianAccidentsRepository bound to the session"""
        self.session = session

    def save(self, pedestrian_Accident: pedestrian_Accident) -> pedestrian_Accident:
        """
        Add an pedestrian_Accident to the database.

        The given pedestrian_Accident instance becomes managed by the session and,
        after commit, is synchronized with the corresponding database row.

        Args:
            pedestrian_Accident: The pedestrian_Accident object to add to the database.

        Returns:
            The same pedestrian_Accident object, now stored to the database.
        """
        self.session.add(pedestrian_Accident)
        self.session.commit()
        return pedestrian_Accident

    def get_all(self) -> list[pedestrian_Accident]:
        """Returns A list of all the pedestrian_Accident in the database"""
        return (
            self.session.query(pedestrian_Accident)
            .all()
        )
