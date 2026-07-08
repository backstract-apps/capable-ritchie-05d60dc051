from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AiRecommendations(Base):
    __tablename__ = "ai_recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    snapshot_id = Column(Integer)
    category = Column(String)
    recommendation_text = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Alerts(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    location_id = Column(Integer)
    alert_type = Column(String)
    severity = Column(String, nullable=True)
    headline = Column(String)
    ai_explanation = Column(String, nullable=True)
    issued_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_read = Column(Integer, nullable=True)
    is_dismissed = Column(Integer, nullable=True)


class Forecasts(Base):
    __tablename__ = "forecasts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    location_id = Column(Integer)
    forecast_type = Column(String)
    valid_from_dt = Column(DateTime, server_default=text_sql("now()"))
    valid_to_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    temperature_high = Column(Float, nullable=True)
    temperature_low = Column(Float, nullable=True)
    precipitation_probability = Column(Integer, nullable=True)
    precipitation_amount = Column(Float, nullable=True)
    condition_code = Column(String, nullable=True)
    wind_speed = Column(Float, nullable=True)
    uv_index = Column(Integer, nullable=True)
    sunrise_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    sunset_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    moonrise_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    moonset_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    moon_phase = Column(String, nullable=True)


class Locations(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    pin_code = Column(String, nullable=True)
    country = Column(String, nullable=True)
    timezone = Column(String, nullable=True)
    is_gps_auto = Column(Integer, nullable=True)
    is_favorite = Column(Integer, nullable=True)
    sort_order = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    unit_system = Column(String, nullable=True)
    notification_enabled = Column(Integer, nullable=True)
    theme_preference = Column(String, nullable=True)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WeatherSnapshots(Base):
    __tablename__ = "weather_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    location_id = Column(Integer)
    timestamp_dt = Column(DateTime, server_default=text_sql("now()"))
    temperature = Column(Float, nullable=True)
    feels_like = Column(Float, nullable=True)
    humidity = Column(Integer, nullable=True)
    wind_speed = Column(Float, nullable=True)
    wind_direction = Column(Integer, nullable=True)
    uv_index = Column(Integer, nullable=True)
    pressure = Column(Float, nullable=True)
    visibility = Column(Float, nullable=True)
    dew_point = Column(Float, nullable=True)
    cloud_cover = Column(Integer, nullable=True)
    condition_code = Column(String, nullable=True)
    condition_label = Column(String, nullable=True)
    aqi = Column(Integer, nullable=True)
    pm25 = Column(Float, nullable=True)
    pm10 = Column(Float, nullable=True)
    co = Column(Float, nullable=True)
    ozone = Column(Float, nullable=True)
    so2 = Column(Float, nullable=True)
    no2 = Column(Float, nullable=True)
    ai_summary_text = Column(String, nullable=True)


