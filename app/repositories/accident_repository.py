from sqlalchemy.orm import Session
from app.model.Accident import Accident

class accidentsRepository:

    def __init__(self, session: Session) -> None:
        """Create a accidentsRepository bound to the session"""
        self.session = session

    def save(self, Accident: Accident) -> Accident:
        """
        Add an Accident to the database.

        The given Accident instance becomes managed by the session and,
        after commit, is synchronized with the corresponding database row.

        Args:
            Accident: The Accident object to add to the database.

        Returns:
            The same Accident object, now stored to the database.
        """
        self.session.add(Accident)
        self.session.commit()
        return Accident

    def get_all(self) -> list[Accident]:
        """Returns A list of all the Accident in the database"""
        return (
            self.session.query(Accident)
            .all()
        )

