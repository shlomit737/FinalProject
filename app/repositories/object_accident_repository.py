from sqlalchemy.orm import Session
from app.model.object_accident import object_Accident

class objectAccidentsRepository:

    def __init__(self, session: Session) -> None:
        """Create a objectAccidentsRepository bound to the session"""
        self.session = session

    def save(self, object_Accident: object_Accident) -> object_Accident:
        """
        Add an object_Accident to the database.

        The given object_Accident instance becomes managed by the session and,
        after commit, is synchronized with the corresponding database row.

        Args:
            object_Accident: The object_Accident object to add to the database.

        Returns:
            The same object_Accident object, now stored to the database.
        """
        self.session.add(object_Accident)
        self.session.commit()
        return object_Accident

    def get_all(self) -> list[object_Accident]:
        """Returns A list of all the object_Accident in the database"""
        return (
            self.session.query(object_Accident)
            .all()
        )