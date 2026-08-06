from app.db.base import Base
from sqlalchemy.orm import relationship
from sqlalchemy import (
    Column,
    String,
    BigInteger
)

class AccidentsTypes(Base):
    __tablename__ = "accidents_types"

    accidents_type_id = Column("קוד סוג תאונה", BigInteger, primary_key=True)
    accidents_type = Column("סוג תאונה", String(50))


    accidents_raw = relationship("Accident", back_populates="accidents_types")

    def to_dict(self):
        return {
            "accidents_type_id": self.accidents_type_id,
            "accidents_type": self.accidents_type,
        }