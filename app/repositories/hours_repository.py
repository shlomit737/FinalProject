from sqlalchemy.orm import Session
from app.model.hours import Hours


class HoursRepository:

    def __init__(self, session: Session):
        self.session = session

    def get_all(self):
        return self.session.query(Hours).all()