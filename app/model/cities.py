from app.db.base import Base
from sqlalchemy.orm import relationship
from sqlalchemy import (
    Column,
    ForeignKey,
    String,
    BigInteger
)

class Cities(Base):
    __tablename__ = "cities"

    city_id = Column("קוד ישוב", BigInteger, primary_key=True)
    city_name = Column("שם ישוב", String(50))


    accidents_raw = relationship("Accident", back_populates="cities")

    def to_dict(self):
        return {
            "city_id": self.city_id,
            "city_name": self.city_name,
        }