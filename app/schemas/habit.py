from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field

# ---- Catalog objects ----
class HabitBase(BaseModel):
    code: str = Field(..., max_length=64)
    title: str = Field(..., max_length=160)
    description: str
    difficulty: str = Field("easy", pattern="^(easy|medium|hard)$")
    active: bool = True

class HabitCreate(HabitBase):
    tags: List[str] = []

class HabitUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    difficulty: Optional[str] = Field(None, pattern="^(easy|medium|hard)$")
    active: Optional[bool] = None
    tags: Optional[List[str]] = None

class HabitOut(HabitBase):
    id: int
    tags: List[str] = []
    class Config:
        from_attributes = True

# ---- Assignments & actions ----
class UserHabitOut(BaseModel):
    id: int
    habit_id: int
    assigned_for: date
    completed: bool
    completed_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class HabitCompleteIn(BaseModel):
    note: Optional[str] = Field(default=None, max_length=240)
