from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_locations(
    request: Request,
    db: Session,
):

    query = db.query(models.Locations)

    locations_all = query.all()
    locations_all = (
        [new_data.to_dict() for new_data in locations_all]
        if locations_all
        else locations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"locations_all": locations_all},
    }
    return res


async def get_locations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Locations)
    query = query.filter(and_(models.Locations.id == id))

    locations_one = query.first()

    locations_one = (
        (
            locations_one.to_dict()
            if hasattr(locations_one, "to_dict")
            else vars(locations_one)
        )
        if locations_one
        else locations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"locations_one": locations_one},
    }
    return res


async def get_ai_recommendations(
    request: Request,
    db: Session,
):

    query = db.query(models.AiRecommendations)

    ai_recommendations_all = query.all()
    ai_recommendations_all = (
        [new_data.to_dict() for new_data in ai_recommendations_all]
        if ai_recommendations_all
        else ai_recommendations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_recommendations_all": ai_recommendations_all},
    }
    return res


async def post_locations(
    request: Request,
    db: Session,
    raw_data: schemas.PostLocations,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    pin_code: str = raw_data.pin_code
    country: str = raw_data.country
    timezone: str = raw_data.timezone
    is_gps_auto: Union[int, float] = raw_data.is_gps_auto
    is_favorite: Union[int, float] = raw_data.is_favorite
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "country": country,
        "user_id": user_id,
        "latitude": latitude,
        "pin_code": pin_code,
        "timezone": timezone,
        "longitude": longitude,
        "sort_order": sort_order,
        "is_favorite": is_favorite,
        "is_gps_auto": is_gps_auto,
        "created_at_dt": created_at_dt,
    }
    new_locations = models.Locations(**record_to_be_added)
    db.add(new_locations)
    db.commit()
    db.refresh(new_locations)
    locations_inserted_record = new_locations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"locations_inserted_record": locations_inserted_record},
    }
    return res


async def get_ai_recommendations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiRecommendations)
    query = query.filter(and_(models.AiRecommendations.id == id))

    ai_recommendations_one = query.first()

    ai_recommendations_one = (
        (
            ai_recommendations_one.to_dict()
            if hasattr(ai_recommendations_one, "to_dict")
            else vars(ai_recommendations_one)
        )
        if ai_recommendations_one
        else ai_recommendations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_recommendations_one": ai_recommendations_one},
    }
    return res


async def get_alerts(
    request: Request,
    db: Session,
):

    query = db.query(models.Alerts)

    alerts_all = query.all()
    alerts_all = (
        [new_data.to_dict() for new_data in alerts_all] if alerts_all else alerts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alerts_all": alerts_all},
    }
    return res


async def get_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Alerts)
    query = query.filter(and_(models.Alerts.id == id))

    alerts_one = query.first()

    alerts_one = (
        (alerts_one.to_dict() if hasattr(alerts_one, "to_dict") else vars(alerts_one))
        if alerts_one
        else alerts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alerts_one": alerts_one},
    }
    return res


async def post_alerts(
    request: Request,
    db: Session,
    raw_data: schemas.PostAlerts,
):
    location_id: Union[int, float] = raw_data.location_id
    alert_type: str = raw_data.alert_type
    severity: str = raw_data.severity
    headline: str = raw_data.headline
    ai_explanation: str = raw_data.ai_explanation
    issued_at_dt: str = convert_to_datetime(raw_data.issued_at_dt)
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_read: Union[int, float] = raw_data.is_read
    is_dismissed: Union[int, float] = raw_data.is_dismissed

    record_to_be_added = {
        "is_read": is_read,
        "headline": headline,
        "severity": severity,
        "alert_type": alert_type,
        "location_id": location_id,
        "is_dismissed": is_dismissed,
        "issued_at_dt": issued_at_dt,
        "expires_at_dt": expires_at_dt,
        "ai_explanation": ai_explanation,
    }
    new_alerts = models.Alerts(**record_to_be_added)
    db.add(new_alerts)
    db.commit()
    db.refresh(new_alerts)
    alerts_inserted_record = new_alerts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alerts_inserted_record": alerts_inserted_record},
    }
    return res


async def put_alerts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAlertsId,
):
    id: str = raw_data.id
    location_id: Union[int, float] = raw_data.location_id
    alert_type: str = raw_data.alert_type
    severity: str = raw_data.severity
    headline: str = raw_data.headline
    ai_explanation: str = raw_data.ai_explanation
    issued_at_dt: str = convert_to_datetime(raw_data.issued_at_dt)
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_read: Union[int, float] = raw_data.is_read
    is_dismissed: Union[int, float] = raw_data.is_dismissed

    query = db.query(models.Alerts)
    query = query.filter(and_(models.Alerts.id == id))
    alerts_edited_record = query.first()

    if alerts_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "headline": headline,
            "severity": severity,
            "alert_type": alert_type,
            "location_id": location_id,
            "is_dismissed": is_dismissed,
            "issued_at_dt": issued_at_dt,
            "expires_at_dt": expires_at_dt,
            "ai_explanation": ai_explanation,
        }.items():
            setattr(alerts_edited_record, key, value)

        db.commit()

        db.refresh(alerts_edited_record)

        alerts_edited_record = (
            alerts_edited_record.to_dict()
            if hasattr(alerts_edited_record, "to_dict")
            else vars(alerts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alerts_edited_record": alerts_edited_record},
    }
    return res


async def delete_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Alerts)
    query = query.filter(and_(models.Alerts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        alerts_deleted = record_to_delete.to_dict()
    else:
        alerts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alerts_deleted": alerts_deleted},
    }
    return res


async def put_locations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLocationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    pin_code: str = raw_data.pin_code
    country: str = raw_data.country
    timezone: str = raw_data.timezone
    is_gps_auto: Union[int, float] = raw_data.is_gps_auto
    is_favorite: Union[int, float] = raw_data.is_favorite
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Locations)
    query = query.filter(and_(models.Locations.id == id))
    locations_edited_record = query.first()

    if locations_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "country": country,
            "user_id": user_id,
            "latitude": latitude,
            "pin_code": pin_code,
            "timezone": timezone,
            "longitude": longitude,
            "sort_order": sort_order,
            "is_favorite": is_favorite,
            "is_gps_auto": is_gps_auto,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(locations_edited_record, key, value)

        db.commit()

        db.refresh(locations_edited_record)

        locations_edited_record = (
            locations_edited_record.to_dict()
            if hasattr(locations_edited_record, "to_dict")
            else vars(locations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"locations_edited_record": locations_edited_record},
    }
    return res


async def delete_locations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Locations)
    query = query.filter(and_(models.Locations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        locations_deleted = record_to_delete.to_dict()
    else:
        locations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"locations_deleted": locations_deleted},
    }
    return res


async def get_weather_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.WeatherSnapshots)

    weather_snapshots_all = query.all()
    weather_snapshots_all = (
        [new_data.to_dict() for new_data in weather_snapshots_all]
        if weather_snapshots_all
        else weather_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_snapshots_all": weather_snapshots_all},
    }
    return res


async def get_user_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.UserSettings)

    user_settings_all = query.all()
    user_settings_all = (
        [new_data.to_dict() for new_data in user_settings_all]
        if user_settings_all
        else user_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_all": user_settings_all},
    }
    return res


async def get_forecasts(
    request: Request,
    db: Session,
):

    query = db.query(models.Forecasts)

    forecasts_all = query.all()
    forecasts_all = (
        [new_data.to_dict() for new_data in forecasts_all]
        if forecasts_all
        else forecasts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"forecasts_all": forecasts_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def post_ai_recommendations(
    request: Request,
    db: Session,
    raw_data: schemas.PostAiRecommendations,
):
    snapshot_id: Union[int, float] = raw_data.snapshot_id
    category: str = raw_data.category
    recommendation_text: str = raw_data.recommendation_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "category": category,
        "snapshot_id": snapshot_id,
        "created_at_dt": created_at_dt,
        "recommendation_text": recommendation_text,
    }
    new_ai_recommendations = models.AiRecommendations(**record_to_be_added)
    db.add(new_ai_recommendations)
    db.commit()
    db.refresh(new_ai_recommendations)
    ai_recommendations_inserted_record = new_ai_recommendations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ai_recommendations_inserted_record": ai_recommendations_inserted_record
        },
    }
    return res


async def get_weather_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WeatherSnapshots)
    query = query.filter(and_(models.WeatherSnapshots.id == id))

    weather_snapshots_one = query.first()

    weather_snapshots_one = (
        (
            weather_snapshots_one.to_dict()
            if hasattr(weather_snapshots_one, "to_dict")
            else vars(weather_snapshots_one)
        )
        if weather_snapshots_one
        else weather_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_snapshots_one": weather_snapshots_one},
    }
    return res


async def post_weather_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostWeatherSnapshots,
):
    location_id: Union[int, float] = raw_data.location_id
    timestamp_dt: str = convert_to_datetime(raw_data.timestamp_dt)
    temperature: float = raw_data.temperature
    feels_like: float = raw_data.feels_like
    humidity: Union[int, float] = raw_data.humidity
    wind_speed: float = raw_data.wind_speed
    wind_direction: Union[int, float] = raw_data.wind_direction
    uv_index: Union[int, float] = raw_data.uv_index
    pressure: float = raw_data.pressure
    visibility: float = raw_data.visibility
    dew_point: float = raw_data.dew_point
    cloud_cover: Union[int, float] = raw_data.cloud_cover
    condition_code: str = raw_data.condition_code
    condition_label: str = raw_data.condition_label
    aqi: Union[int, float] = raw_data.aqi
    pm25: float = raw_data.pm25
    pm10: float = raw_data.pm10
    co: float = raw_data.co
    ozone: float = raw_data.ozone
    so2: float = raw_data.so2
    no2: float = raw_data.no2
    ai_summary_text: str = raw_data.ai_summary_text

    record_to_be_added = {
        "co": co,
        "aqi": aqi,
        "no2": no2,
        "so2": so2,
        "pm10": pm10,
        "pm25": pm25,
        "ozone": ozone,
        "humidity": humidity,
        "pressure": pressure,
        "uv_index": uv_index,
        "dew_point": dew_point,
        "feels_like": feels_like,
        "visibility": visibility,
        "wind_speed": wind_speed,
        "cloud_cover": cloud_cover,
        "location_id": location_id,
        "temperature": temperature,
        "timestamp_dt": timestamp_dt,
        "condition_code": condition_code,
        "wind_direction": wind_direction,
        "ai_summary_text": ai_summary_text,
        "condition_label": condition_label,
    }
    new_weather_snapshots = models.WeatherSnapshots(**record_to_be_added)
    db.add(new_weather_snapshots)
    db.commit()
    db.refresh(new_weather_snapshots)
    weather_snapshots_inserted_record = new_weather_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "weather_snapshots_inserted_record": weather_snapshots_inserted_record
        },
    }
    return res


async def put_weather_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWeatherSnapshotsId,
):
    id: str = raw_data.id
    location_id: Union[int, float] = raw_data.location_id
    timestamp_dt: str = convert_to_datetime(raw_data.timestamp_dt)
    temperature: float = raw_data.temperature
    feels_like: float = raw_data.feels_like
    humidity: Union[int, float] = raw_data.humidity
    wind_speed: float = raw_data.wind_speed
    wind_direction: Union[int, float] = raw_data.wind_direction
    uv_index: Union[int, float] = raw_data.uv_index
    pressure: float = raw_data.pressure
    visibility: float = raw_data.visibility
    dew_point: float = raw_data.dew_point
    cloud_cover: Union[int, float] = raw_data.cloud_cover
    condition_code: str = raw_data.condition_code
    condition_label: str = raw_data.condition_label
    aqi: Union[int, float] = raw_data.aqi
    pm25: float = raw_data.pm25
    pm10: float = raw_data.pm10
    co: float = raw_data.co
    ozone: float = raw_data.ozone
    so2: float = raw_data.so2
    no2: float = raw_data.no2
    ai_summary_text: str = raw_data.ai_summary_text

    query = db.query(models.WeatherSnapshots)
    query = query.filter(and_(models.WeatherSnapshots.id == id))
    weather_snapshots_edited_record = query.first()

    if weather_snapshots_edited_record:
        for key, value in {
            "co": co,
            "id": id,
            "aqi": aqi,
            "no2": no2,
            "so2": so2,
            "pm10": pm10,
            "pm25": pm25,
            "ozone": ozone,
            "humidity": humidity,
            "pressure": pressure,
            "uv_index": uv_index,
            "dew_point": dew_point,
            "feels_like": feels_like,
            "visibility": visibility,
            "wind_speed": wind_speed,
            "cloud_cover": cloud_cover,
            "location_id": location_id,
            "temperature": temperature,
            "timestamp_dt": timestamp_dt,
            "condition_code": condition_code,
            "wind_direction": wind_direction,
            "ai_summary_text": ai_summary_text,
            "condition_label": condition_label,
        }.items():
            setattr(weather_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(weather_snapshots_edited_record)

        weather_snapshots_edited_record = (
            weather_snapshots_edited_record.to_dict()
            if hasattr(weather_snapshots_edited_record, "to_dict")
            else vars(weather_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_snapshots_edited_record": weather_snapshots_edited_record},
    }
    return res


async def delete_weather_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WeatherSnapshots)
    query = query.filter(and_(models.WeatherSnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        weather_snapshots_deleted = record_to_delete.to_dict()
    else:
        weather_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_snapshots_deleted": weather_snapshots_deleted},
    }
    return res


async def get_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    user_settings_one = query.first()

    user_settings_one = (
        (
            user_settings_one.to_dict()
            if hasattr(user_settings_one, "to_dict")
            else vars(user_settings_one)
        )
        if user_settings_one
        else user_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_one": user_settings_one},
    }
    return res


async def post_user_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    unit_system: str = raw_data.unit_system
    notification_enabled: Union[int, float] = raw_data.notification_enabled
    theme_preference: str = raw_data.theme_preference

    record_to_be_added = {
        "user_id": user_id,
        "unit_system": unit_system,
        "theme_preference": theme_preference,
        "notification_enabled": notification_enabled,
    }
    new_user_settings = models.UserSettings(**record_to_be_added)
    db.add(new_user_settings)
    db.commit()
    db.refresh(new_user_settings)
    user_settings_inserted_record = new_user_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_inserted_record": user_settings_inserted_record},
    }
    return res


async def put_user_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    unit_system: str = raw_data.unit_system
    notification_enabled: Union[int, float] = raw_data.notification_enabled
    theme_preference: str = raw_data.theme_preference

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))
    user_settings_edited_record = query.first()

    if user_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "unit_system": unit_system,
            "theme_preference": theme_preference,
            "notification_enabled": notification_enabled,
        }.items():
            setattr(user_settings_edited_record, key, value)

        db.commit()

        db.refresh(user_settings_edited_record)

        user_settings_edited_record = (
            user_settings_edited_record.to_dict()
            if hasattr(user_settings_edited_record, "to_dict")
            else vars(user_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_edited_record": user_settings_edited_record},
    }
    return res


async def delete_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_settings_deleted = record_to_delete.to_dict()
    else:
        user_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_deleted": user_settings_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_ai_recommendations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAiRecommendationsId,
):
    id: str = raw_data.id
    snapshot_id: Union[int, float] = raw_data.snapshot_id
    category: str = raw_data.category
    recommendation_text: str = raw_data.recommendation_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AiRecommendations)
    query = query.filter(and_(models.AiRecommendations.id == id))
    ai_recommendations_edited_record = query.first()

    if ai_recommendations_edited_record:
        for key, value in {
            "id": id,
            "category": category,
            "snapshot_id": snapshot_id,
            "created_at_dt": created_at_dt,
            "recommendation_text": recommendation_text,
        }.items():
            setattr(ai_recommendations_edited_record, key, value)

        db.commit()

        db.refresh(ai_recommendations_edited_record)

        ai_recommendations_edited_record = (
            ai_recommendations_edited_record.to_dict()
            if hasattr(ai_recommendations_edited_record, "to_dict")
            else vars(ai_recommendations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_recommendations_edited_record": ai_recommendations_edited_record},
    }
    return res


async def delete_ai_recommendations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiRecommendations)
    query = query.filter(and_(models.AiRecommendations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ai_recommendations_deleted = record_to_delete.to_dict()
    else:
        ai_recommendations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_recommendations_deleted": ai_recommendations_deleted},
    }
    return res


async def get_forecasts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Forecasts)
    query = query.filter(and_(models.Forecasts.id == id))

    forecasts_one = query.first()

    forecasts_one = (
        (
            forecasts_one.to_dict()
            if hasattr(forecasts_one, "to_dict")
            else vars(forecasts_one)
        )
        if forecasts_one
        else forecasts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"forecasts_one": forecasts_one},
    }
    return res


async def post_forecasts(
    request: Request,
    db: Session,
    raw_data: schemas.PostForecasts,
):
    location_id: Union[int, float] = raw_data.location_id
    forecast_type: str = raw_data.forecast_type
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_to_dt: str = convert_to_datetime(raw_data.valid_to_dt)
    temperature_high: float = raw_data.temperature_high
    temperature_low: float = raw_data.temperature_low
    precipitation_probability: Union[int, float] = raw_data.precipitation_probability
    precipitation_amount: float = raw_data.precipitation_amount
    condition_code: str = raw_data.condition_code
    wind_speed: float = raw_data.wind_speed
    uv_index: Union[int, float] = raw_data.uv_index
    sunrise_dt: str = convert_to_datetime(raw_data.sunrise_dt)
    sunset_dt: str = convert_to_datetime(raw_data.sunset_dt)
    moonrise_dt: str = convert_to_datetime(raw_data.moonrise_dt)
    moonset_dt: str = convert_to_datetime(raw_data.moonset_dt)
    moon_phase: str = raw_data.moon_phase

    record_to_be_added = {
        "uv_index": uv_index,
        "sunset_dt": sunset_dt,
        "moon_phase": moon_phase,
        "moonset_dt": moonset_dt,
        "sunrise_dt": sunrise_dt,
        "wind_speed": wind_speed,
        "location_id": location_id,
        "moonrise_dt": moonrise_dt,
        "valid_to_dt": valid_to_dt,
        "forecast_type": forecast_type,
        "valid_from_dt": valid_from_dt,
        "condition_code": condition_code,
        "temperature_low": temperature_low,
        "temperature_high": temperature_high,
        "precipitation_amount": precipitation_amount,
        "precipitation_probability": precipitation_probability,
    }
    new_forecasts = models.Forecasts(**record_to_be_added)
    db.add(new_forecasts)
    db.commit()
    db.refresh(new_forecasts)
    forecasts_inserted_record = new_forecasts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"forecasts_inserted_record": forecasts_inserted_record},
    }
    return res


async def put_forecasts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutForecastsId,
):
    id: str = raw_data.id
    location_id: Union[int, float] = raw_data.location_id
    forecast_type: str = raw_data.forecast_type
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_to_dt: str = convert_to_datetime(raw_data.valid_to_dt)
    temperature_high: float = raw_data.temperature_high
    temperature_low: float = raw_data.temperature_low
    precipitation_probability: Union[int, float] = raw_data.precipitation_probability
    precipitation_amount: float = raw_data.precipitation_amount
    condition_code: str = raw_data.condition_code
    wind_speed: float = raw_data.wind_speed
    uv_index: Union[int, float] = raw_data.uv_index
    sunrise_dt: str = convert_to_datetime(raw_data.sunrise_dt)
    sunset_dt: str = convert_to_datetime(raw_data.sunset_dt)
    moonrise_dt: str = convert_to_datetime(raw_data.moonrise_dt)
    moonset_dt: str = convert_to_datetime(raw_data.moonset_dt)
    moon_phase: str = raw_data.moon_phase

    query = db.query(models.Forecasts)
    query = query.filter(and_(models.Forecasts.id == id))
    forecasts_edited_record = query.first()

    if forecasts_edited_record:
        for key, value in {
            "id": id,
            "uv_index": uv_index,
            "sunset_dt": sunset_dt,
            "moon_phase": moon_phase,
            "moonset_dt": moonset_dt,
            "sunrise_dt": sunrise_dt,
            "wind_speed": wind_speed,
            "location_id": location_id,
            "moonrise_dt": moonrise_dt,
            "valid_to_dt": valid_to_dt,
            "forecast_type": forecast_type,
            "valid_from_dt": valid_from_dt,
            "condition_code": condition_code,
            "temperature_low": temperature_low,
            "temperature_high": temperature_high,
            "precipitation_amount": precipitation_amount,
            "precipitation_probability": precipitation_probability,
        }.items():
            setattr(forecasts_edited_record, key, value)

        db.commit()

        db.refresh(forecasts_edited_record)

        forecasts_edited_record = (
            forecasts_edited_record.to_dict()
            if hasattr(forecasts_edited_record, "to_dict")
            else vars(forecasts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"forecasts_edited_record": forecasts_edited_record},
    }
    return res


async def delete_forecasts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Forecasts)
    query = query.filter(and_(models.Forecasts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        forecasts_deleted = record_to_delete.to_dict()
    else:
        forecasts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"forecasts_deleted": forecasts_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtYXJibGVhcmNoY2hzdGFsb2phQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImE5OTY5ZjZjYTc4ZDRhYWE4NWZhYTUzODNmMmE4Yjc1IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIk1hcmJsZSBBcmNoQ0hTLCBUYWxvamEiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODQxMTI5OTEsICJleHBpcnlfdGltZSI6IDE3ODQxMTI5OTF9SLlxl7BY5arzx34YOG24HnnYI-3UYUs3dgcU5hAEJddIsPV1BPvi2Y0GnsfrEZeV76iarDa2MW06SjWIhU0ZAg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_4ca752c93bea4f93b8962264508e0a60",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """gkFL9mZX3VbRporUddnqw-IszsXbHV8O-ASOGPWEuXU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """gkFL9mZX3VbRporUddnqw-IszsXbHV8O-ASOGPWEuXU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """gkFL9mZX3VbRporUddnqw-IszsXbHV8O-ASOGPWEuXU=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
