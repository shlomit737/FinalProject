from sqlalchemy.orm import Session
from app.model.accidents_types import AccidentsTypes


class AccidentsTypesRepository:

    def __init__(self, session: Session):
        self.session = session

    def get_all(self):
        return self.session.query(AccidentsTypes).all()

    