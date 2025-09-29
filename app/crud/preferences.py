from sqlalchemy.orm import Session
from typing import Optional
from app.models.preferences import UserPreferences
from app.schemas.preferences import PreferencesIn

def get_by_user(db: Session, user_id: str) -> Optional[UserPreferences]:
    return db.query(UserPreferences).filter(UserPreferences.user_id == user_id).first()

def upsert(db: Session, user_id: str, data: PreferencesIn) -> UserPreferences:
    obj = get_by_user(db, user_id)
    if not obj:
        obj = UserPreferences(user_id=user_id)
        db.add(obj)
        db.flush()  # get defaults

    if data.mood_scale_max is not None:
        obj.mood_scale_max = data.mood_scale_max
    if data.timezone is not None:
        obj.timezone = data.timezone
    if data.reminders_enabled is not None:
        obj.reminders_enabled = data.reminders_enabled
    if data.reminder_time is not None:
        obj.reminder_time = data.reminder_time

    db.commit()
    db.refresh(obj)
    return obj
