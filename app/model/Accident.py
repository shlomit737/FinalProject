from sqlalchemy.orm import relationship
from sqlalchemy import (
    Column,
    ForeignKey,
    String,
    Integer,
    Float,
    BigInteger
)
from app.db.base import Base

class Accident(Base):
    __tablename__ = "accidents_raw"
    
    accident_id = Column("מספר תאונה", BigInteger, primary_key = True)
    accident_severity = Column("חומרת התאונה", String(50), nullable=False) 
    accident_road_condition = Column("תקינות הדרך", String(50))
    accident_lighting = Column("תאורה", String(50))
    accident_road_width = Column("רוחב הכביש", String(50))
    accident_hour = Column("קוד שעת תאונה", BigInteger, ForeignKey("hours.קוד שעת תאונה"))
    accident_type = Column("קוד סוג תאונה", BigInteger, ForeignKey("accidents_types.קוד סוג תאונה"))
    accident_city = Column("קוד יישוב", BigInteger, ForeignKey("cities.קוד ישוב"))
    accident_road_sign = Column("סימון\תמרור", String(50))
    accident_day_type = Column("סוג יום", String(50))
    accident_road_type = Column("סוג דרך", String(50))
    accident_weather = Column("מזג אוויר", String(50))
    accident_road_surface = Column("מצב פני הכביש", String(50))
    accident_speed_limit = Column("מהירות מותרת", Integer)
    accident_police_unit = Column("יחידה משטרתית", String(50))
    accident_day_night = Column("יום/לילה", String(20))
    accident_day_of_week = Column("יום בשבוע", String(20))
    accident_month = Column("חודש תאונה", Integer)
    accident_multi_lane_road = Column("דרך רב מסלולית", String(20))
    accident_single_lane_road = Column("דרך חד מסלולית", String(20))
    accident_Latitude = Column("data_converted.Latitude", Float)
    accident_Longitude = Column("data_converted.Longitude", Float)

    #one to one relationship between pedestrian_Accident, object_Accident, predictions and Accident
    accidents_with_objects = relationship("object_Accident", back_populates="accidents_raw", uselist=False)
    pedestrian_accidents = relationship("pedestrian_Accident", back_populates="accidents_raw", uselist=False)
    predictions = relationship("Prediction", back_populates="accidents_raw", uselist=False)
    #one to many relationship between accidents_types, cities, hours and Accident
    accidents_types = relationship("AccidentsTypes", back_populates="accidents_raw")
    cities = relationship("Cities", back_populates="accidents_raw")
    hours = relationship("Hours", back_populates="accidents_raw")

    def to_dict(self) -> dict:
        """Serialize using Hebrew DB column names (required by ML preprocessing)."""
        return {
            column.name: getattr(self, attr_key)
            for attr_key, column in self.__mapper__.columns.items()
    } 
