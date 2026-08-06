from sqlalchemy.orm import relationship
from sqlalchemy import (
    Column,
    ForeignKey,
    String,
    Integer,
    Float,
    DateTime,
    BigInteger
)
from app.db.base import Base
from datetime import datetime


class Prediction(Base):
    __tablename__ = "predictions"

    prediction_id = Column(Integer, primary_key=True, autoincrement=True)
    accident_id = Column(BigInteger, ForeignKey("accidents_raw.מספר תאונה"))
    predicted_severity = Column(String(50), nullable=False)
    prediction_probability = Column(Float)
    actual_severity = Column(String(50), nullable=False)
    prediction_date = Column(DateTime, nullable=False, default=datetime.now)

    # one to one relationship between Prediction and Accident
    accidents_raw = relationship("Accident", back_populates="predictions")
