from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from app.models.mood import Mood
from app.schemas.mood import MoodCreate, MoodUpdate
from datetime import datetime

def create(db: Session, user_id: str, data: MoodCreate) -> Mood:
    obj = Mood(user_id=user_id, mood_level=data.mood_level, note=data.note)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def get(db: Session, mood_id: str) -> Optional[Mood]:
    return db.query(Mood).filter(Mood.id == mood_id).first()

def get_multi_by_user(
    db: Session,
    user_id: str,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[Mood]:
    q = db.query(Mood).filter(Mood.user_id == user_id, Mood.is_active == True)
    if date_from:
        q = q.filter(Mood.created_at >= date_from)
    if date_to:
        q = q.filter(Mood.created_at <= date_to)
    return q.order_by(Mood.created_at.desc()).offset(skip).limit(limit).all()

def get_multi_all(
    db: Session,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[Mood]:
    q = db.query(Mood).filter(Mood.is_active == True)
    if date_from:
        q = q.filter(Mood.created_at >= date_from)
    if date_to:
        q = q.filter(Mood.created_at <= date_to)
    return q.order_by(Mood.created_at.desc()).offset(skip).limit(limit).all()

def update(db: Session, mood: Mood, data: MoodUpdate) -> Mood:
    if data.mood_level is not None:
        mood.mood_level = data.mood_level
    if data.note is not None:
        mood.note = data.note
    db.commit()
    db.refresh(mood)
    return mood

def delete(db: Session, mood: Mood) -> None:
    mood.is_active = False
    # db.delete(mood)
    db.commit()

# Simple per-day stats for a user
from datetime import datetime
def daily_stats(
    db: Session,
    user_id: str,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
) -> List[Tuple[datetime, float, int]]:
    q = db.query(
        func.date(Mood.created_at).label("d"),
        func.avg(Mood.mood_level).label("avg_mood"),
        func.count(Mood.id).label("cnt"),
    ).filter(Mood.user_id == user_id)

    if date_from:
        q = q.filter(Mood.created_at >= date_from)
    if date_to:
        q = q.filter(Mood.created_at <= date_to)

    q = q.group_by(func.date(Mood.created_at)).order_by(func.date(Mood.created_at))
    return [(row.d, float(row.avg_mood), int(row.cnt)) for row in q.all()]
