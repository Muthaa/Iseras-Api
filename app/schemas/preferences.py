from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import time, datetime

class PreferencesIn(BaseModel):
    mood_scale_max: Optional[int] = Field(None, description="5 or 10")
    timezone: Optional[str] = None
    reminders_enabled: Optional[bool] = None
    reminder_time: Optional[time] = None

    @field_validator("mood_scale_max")
    @classmethod
    def valid_scale(cls, v):
        if v is not None and v not in (5, 10):
            raise ValueError("mood_scale_max must be 5 or 10")
        return v

class PreferencesOut(BaseModel):
    user_id: str
    mood_scale_max: int
    timezone: Optional[str]
    reminders_enabled: bool
    reminder_time: Optional[time]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
