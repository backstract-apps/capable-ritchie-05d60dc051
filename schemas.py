from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AiRecommendations(BaseModel):
    snapshot_id: int
    category: str
    recommendation_text: str
    created_at_dt: Optional[Any]=None


class ReadAiRecommendations(BaseModel):
    snapshot_id: int
    category: str
    recommendation_text: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Alerts(BaseModel):
    location_id: int
    alert_type: str
    severity: Optional[str]=None
    headline: str
    ai_explanation: Optional[str]=None
    issued_at_dt: Optional[Any]=None
    expires_at_dt: Optional[Any]=None
    is_read: Optional[Union[int, float]]=None
    is_dismissed: Optional[Union[int, float]]=None


class ReadAlerts(BaseModel):
    location_id: int
    alert_type: str
    severity: Optional[str]=None
    headline: str
    ai_explanation: Optional[str]=None
    issued_at_dt: Optional[Any]=None
    expires_at_dt: Optional[Any]=None
    is_read: Optional[Union[int, float]]=None
    is_dismissed: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class Forecasts(BaseModel):
    location_id: int
    forecast_type: str
    valid_from_dt: Any
    valid_to_dt: Optional[Any]=None
    temperature_high: Optional[float]=None
    temperature_low: Optional[float]=None
    precipitation_probability: Optional[Union[int, float]]=None
    precipitation_amount: Optional[float]=None
    condition_code: Optional[str]=None
    wind_speed: Optional[float]=None
    uv_index: Optional[Union[int, float]]=None
    sunrise_dt: Optional[Any]=None
    sunset_dt: Optional[Any]=None
    moonrise_dt: Optional[Any]=None
    moonset_dt: Optional[Any]=None
    moon_phase: Optional[str]=None


class ReadForecasts(BaseModel):
    location_id: int
    forecast_type: str
    valid_from_dt: Any
    valid_to_dt: Optional[Any]=None
    temperature_high: Optional[float]=None
    temperature_low: Optional[float]=None
    precipitation_probability: Optional[Union[int, float]]=None
    precipitation_amount: Optional[float]=None
    condition_code: Optional[str]=None
    wind_speed: Optional[float]=None
    uv_index: Optional[Union[int, float]]=None
    sunrise_dt: Optional[Any]=None
    sunset_dt: Optional[Any]=None
    moonrise_dt: Optional[Any]=None
    moonset_dt: Optional[Any]=None
    moon_phase: Optional[str]=None
    class Config:
        from_attributes = True


class Locations(BaseModel):
    user_id: int
    name: str
    latitude: float
    longitude: float
    pin_code: Optional[str]=None
    country: Optional[str]=None
    timezone: Optional[str]=None
    is_gps_auto: Optional[Union[int, float]]=None
    is_favorite: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadLocations(BaseModel):
    user_id: int
    name: str
    latitude: float
    longitude: float
    pin_code: Optional[str]=None
    country: Optional[str]=None
    timezone: Optional[str]=None
    is_gps_auto: Optional[Union[int, float]]=None
    is_favorite: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserSettings(BaseModel):
    user_id: int
    unit_system: Optional[str]=None
    notification_enabled: Optional[Union[int, float]]=None
    theme_preference: Optional[str]=None


class ReadUserSettings(BaseModel):
    user_id: int
    unit_system: Optional[str]=None
    notification_enabled: Optional[Union[int, float]]=None
    theme_preference: Optional[str]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WeatherSnapshots(BaseModel):
    location_id: int
    timestamp_dt: Any
    temperature: Optional[float]=None
    feels_like: Optional[float]=None
    humidity: Optional[Union[int, float]]=None
    wind_speed: Optional[float]=None
    wind_direction: Optional[Union[int, float]]=None
    uv_index: Optional[Union[int, float]]=None
    pressure: Optional[float]=None
    visibility: Optional[float]=None
    dew_point: Optional[float]=None
    cloud_cover: Optional[Union[int, float]]=None
    condition_code: Optional[str]=None
    condition_label: Optional[str]=None
    aqi: Optional[Union[int, float]]=None
    pm25: Optional[float]=None
    pm10: Optional[float]=None
    co: Optional[float]=None
    ozone: Optional[float]=None
    so2: Optional[float]=None
    no2: Optional[float]=None
    ai_summary_text: Optional[str]=None


class ReadWeatherSnapshots(BaseModel):
    location_id: int
    timestamp_dt: Any
    temperature: Optional[float]=None
    feels_like: Optional[float]=None
    humidity: Optional[Union[int, float]]=None
    wind_speed: Optional[float]=None
    wind_direction: Optional[Union[int, float]]=None
    uv_index: Optional[Union[int, float]]=None
    pressure: Optional[float]=None
    visibility: Optional[float]=None
    dew_point: Optional[float]=None
    cloud_cover: Optional[Union[int, float]]=None
    condition_code: Optional[str]=None
    condition_label: Optional[str]=None
    aqi: Optional[Union[int, float]]=None
    pm25: Optional[float]=None
    pm10: Optional[float]=None
    co: Optional[float]=None
    ozone: Optional[float]=None
    so2: Optional[float]=None
    no2: Optional[float]=None
    ai_summary_text: Optional[str]=None
    class Config:
        from_attributes = True




class PostLocations(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    pin_code: Optional[str]=None
    country: Optional[str]=None
    timezone: Optional[str]=None
    is_gps_auto: Optional[Union[int, float]]=None
    is_favorite: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAlerts(BaseModel):
    location_id: Union[int, float] = Field(...)
    alert_type: str = Field(..., max_length=50)
    severity: Optional[str]=None
    headline: str = Field(..., max_length=255)
    ai_explanation: Optional[str]=None
    issued_at_dt: Optional[str]=None
    expires_at_dt: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    is_dismissed: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutAlertsId(BaseModel):
    id: str = Field(..., max_length=100)
    location_id: Union[int, float] = Field(...)
    alert_type: str = Field(..., max_length=50)
    severity: Optional[str]=None
    headline: str = Field(..., max_length=255)
    ai_explanation: Optional[str]=None
    issued_at_dt: Optional[str]=None
    expires_at_dt: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    is_dismissed: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutLocationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    pin_code: Optional[str]=None
    country: Optional[str]=None
    timezone: Optional[str]=None
    is_gps_auto: Optional[Union[int, float]]=None
    is_favorite: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAiRecommendations(BaseModel):
    snapshot_id: Union[int, float] = Field(...)
    category: str = Field(..., max_length=50)
    recommendation_text: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWeatherSnapshots(BaseModel):
    location_id: Union[int, float] = Field(...)
    timestamp_dt: str = Field(..., max_length=100)
    temperature: Optional[Any]=None
    feels_like: Optional[Any]=None
    humidity: Optional[Union[int, float]]=None
    wind_speed: Optional[Any]=None
    wind_direction: Optional[Union[int, float]]=None
    uv_index: Optional[Union[int, float]]=None
    pressure: Optional[Any]=None
    visibility: Optional[Any]=None
    dew_point: Optional[Any]=None
    cloud_cover: Optional[Union[int, float]]=None
    condition_code: Optional[str]=None
    condition_label: Optional[str]=None
    aqi: Optional[Union[int, float]]=None
    pm25: Optional[Any]=None
    pm10: Optional[Any]=None
    co: Optional[Any]=None
    ozone: Optional[Any]=None
    so2: Optional[Any]=None
    no2: Optional[Any]=None
    ai_summary_text: Optional[str]=None

    class Config:
        from_attributes = True



class PutWeatherSnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    location_id: Union[int, float] = Field(...)
    timestamp_dt: str = Field(..., max_length=100)
    temperature: Optional[Any]=None
    feels_like: Optional[Any]=None
    humidity: Optional[Union[int, float]]=None
    wind_speed: Optional[Any]=None
    wind_direction: Optional[Union[int, float]]=None
    uv_index: Optional[Union[int, float]]=None
    pressure: Optional[Any]=None
    visibility: Optional[Any]=None
    dew_point: Optional[Any]=None
    cloud_cover: Optional[Union[int, float]]=None
    condition_code: Optional[str]=None
    condition_label: Optional[str]=None
    aqi: Optional[Union[int, float]]=None
    pm25: Optional[Any]=None
    pm10: Optional[Any]=None
    co: Optional[Any]=None
    ozone: Optional[Any]=None
    so2: Optional[Any]=None
    no2: Optional[Any]=None
    ai_summary_text: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserSettings(BaseModel):
    user_id: Union[int, float] = Field(...)
    unit_system: Optional[str]=None
    notification_enabled: Optional[Union[int, float]]=None
    theme_preference: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    unit_system: Optional[str]=None
    notification_enabled: Optional[Union[int, float]]=None
    theme_preference: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAiRecommendationsId(BaseModel):
    id: str = Field(..., max_length=100)
    snapshot_id: Union[int, float] = Field(...)
    category: str = Field(..., max_length=50)
    recommendation_text: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostForecasts(BaseModel):
    location_id: Union[int, float] = Field(...)
    forecast_type: str = Field(..., max_length=20)
    valid_from_dt: str = Field(..., max_length=100)
    valid_to_dt: Optional[str]=None
    temperature_high: Optional[Any]=None
    temperature_low: Optional[Any]=None
    precipitation_probability: Optional[Union[int, float]]=None
    precipitation_amount: Optional[Any]=None
    condition_code: Optional[str]=None
    wind_speed: Optional[Any]=None
    uv_index: Optional[Union[int, float]]=None
    sunrise_dt: Optional[str]=None
    sunset_dt: Optional[str]=None
    moonrise_dt: Optional[str]=None
    moonset_dt: Optional[str]=None
    moon_phase: Optional[str]=None

    class Config:
        from_attributes = True



class PutForecastsId(BaseModel):
    id: str = Field(..., max_length=100)
    location_id: Union[int, float] = Field(...)
    forecast_type: str = Field(..., max_length=20)
    valid_from_dt: str = Field(..., max_length=100)
    valid_to_dt: Optional[str]=None
    temperature_high: Optional[Any]=None
    temperature_low: Optional[Any]=None
    precipitation_probability: Optional[Union[int, float]]=None
    precipitation_amount: Optional[Any]=None
    condition_code: Optional[str]=None
    wind_speed: Optional[Any]=None
    uv_index: Optional[Union[int, float]]=None
    sunrise_dt: Optional[str]=None
    sunset_dt: Optional[str]=None
    moonrise_dt: Optional[str]=None
    moonset_dt: Optional[str]=None
    moon_phase: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetLocationsIdQueryParams(BaseModel):
    """Query parameter validation for get_locations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAiRecommendationsIdQueryParams(BaseModel):
    """Query parameter validation for get_ai_recommendations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAlertsIdQueryParams(BaseModel):
    """Query parameter validation for get_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAlertsIdQueryParams(BaseModel):
    """Query parameter validation for delete_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLocationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_locations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWeatherSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_weather_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWeatherSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_weather_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAiRecommendationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ai_recommendations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetForecastsIdQueryParams(BaseModel):
    """Query parameter validation for get_forecasts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteForecastsIdQueryParams(BaseModel):
    """Query parameter validation for delete_forecasts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
