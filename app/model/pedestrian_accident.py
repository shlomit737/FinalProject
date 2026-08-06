from app.db.base import Base
from sqlalchemy.orm import relationship
from sqlalchemy import (
    Column,
    ForeignKey,
    String,
    BigInteger
)


class pedestrian_Accident(Base):
    __tablename__ = "pedestrian_accidents"

    accident_id = Column("מספר תאונה", BigInteger, ForeignKey("accidents_raw.מספר תאונה"), primary_key = True)
    accident_did_not_cross = Column("לא חצה", String(50))
    accident_crossing_location = Column("מקום חציה", String(50))
    accident_crossing_direction = Column("כיוון חציה", String(50))
    accident_crossing_type = Column("אופן חציה", String(50))

    #one to one relationship between pedestrian_Accident and Accident
    accidents_raw = relationship("Accident", back_populates="pedestrian_accidents")

    def to_dict(self) -> dict:
        """Serialize using Hebrew DB column names (required by ML preprocessing)."""
        return {
            column.name: getattr(self, attr_key)
            for attr_key, column in self.__mapper__.columns.items()
        }