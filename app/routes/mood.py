from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.mood import MoodCreate, MoodUpdate, MoodOut, MoodDailyStat
from app.crud import mood as crud_mood

router = APIRouter(prefix="/moods", tags=["Moods"])

# Create mood (current user)
@router.post("", response_model=MoodOut, status_code=status.HTTP_201_CREATED)
def create_mood(
    payload: MoodCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return crud_mood.create(db, current_user.id, payload)

# List current user's moods
@router.get("", response_model=List[MoodOut])
def list_my_moods(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
):
    return crud_mood.get_multi_by_user(db, current_user.id, date_from, date_to, skip, limit)

# Get one (owner or admin)
@router.get("/{mood_id}", response_model=MoodOut)
def get_mood(
    mood_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    m = crud_mood.get(db, mood_id)
    if not m:
        raise HTTPException(status_code=404, detail="Mood not found")
    if m.user_id != current_user.id and (not current_user.role or current_user.role.name != "admin"):
        raise HTTPException(status_code=403, detail="Not authorized")
    return m

# Update (owner or admin)
@router.put("/{mood_id}", response_model=MoodOut)
def update_mood(
    mood_id: str,
    payload: MoodUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    m = crud_mood.get(db, mood_id)
    if not m:
        raise HTTPException(status_code=404, detail="Mood not found")
    if m.user_id != current_user.id and (not current_user.role or current_user.role.name != "admin"):
        raise HTTPException(status_code=403, detail="Not authorized")
    return crud_mood.update(db, m, payload)

# Delete (owner or admin)
@router.delete("/{mood_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mood(
    mood_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    m = crud_mood.get(db, mood_id)
    if not m:
        raise HTTPException(status_code=404, detail="Mood not found")
    if m.user_id != current_user.id and (not current_user.role or current_user.role.name != "admin"):
        raise HTTPException(status_code=403, detail="Not authorized")
    crud_mood.delete(db, m)
    return None

# Admin list all
@router.get("/admin/all", response_model=List[MoodOut])
def list_all_moods_admin(
    db: Session = Depends(get_db),
    _: User = Depends(require_role(["admin"])),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
):
    return crud_mood.get_multi_all(db, date_from, date_to, skip, limit)

# Simple per-day stats for current user
@router.get("/stats/daily", response_model=List[MoodDailyStat])
def mood_stats_daily(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
):
    rows = crud_mood.daily_stats(db, current_user.id, date_from, date_to)
    return [{"date": d, "avg_mood": avg, "count": cnt} for (d, avg, cnt) in rows]
