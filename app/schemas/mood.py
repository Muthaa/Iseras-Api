from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class MoodCreate(BaseModel):
    mood_level: int = Field(..., ge=1, le=5)  # adjust if you want 1..10
    note: Optional[str] = Field(None, max_length=2000)

class MoodUpdate(BaseModel):
    mood_level: Optional[int] = Field(None, ge=1, le=5)
    note: Optional[str] = Field(None, max_length=2000)

class MoodOut(BaseModel):
    id: str
    user_id: str
    mood_level: int
    note: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# for stats
class MoodDailyStat(BaseModel):
    date: datetime
    avg_mood: float
    count: int
