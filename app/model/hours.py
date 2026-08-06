from app.db.base import Base
from sqlalchemy.orm import relationship
from sqlalchemy import (
    Column,
    ForeignKey,
    String,
    BigInteger
)

class Hours(Base):
    __tablename__ = "hours"

    accident_time_code = Column("קוד שעת תאונה", BigInteger, primary_key = True)
    accidents_time = Column("שעת תאונה", String(50))


    accidents_raw = relationship("Accident", back_populates="hours")

    def to_dict(self):
        return {
            "accident_time_code": self.accident_time_code,
            "accidents_time": self.accidents_time,
        }