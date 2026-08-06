from sqlalchemy.orm import Session
from app.model.cities import Cities


class CitiesRepository:

    def __init__(self, session: Session):
        self.session = session

    def get_all(self):
        return self.session.query(Cities).all()