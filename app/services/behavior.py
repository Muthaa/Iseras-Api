# app/services/behavior.py
from datetime import date, timedelta
from typing import List
from sqlalchemy.orm import Session
from app.models.habit import Habit, HabitTag
from app.models.event import Event
from app.crud.habits import recent_assigned_habit_ids

# simple rules: pick 3 daily
DEFAULT_TAGS_BY_MOOD = {
    "stressed": ["breathing", "grounding", "movement"],
    "anxious":  ["breathing", "journaling", "mindfulness"],
    "low":      ["gratitude", "self_compassion", "movement"],
}

def recent_mood(db: Session, user_id: str):
    since = datetime.utcnow() - timedelta(days=2)
    last = (db.query(Event)
              .filter(Event.user_id == user_id,
                      Event.type == "mood_log",
                      Event.occurred_at >= since)
              .order_by(Event.occurred_at.desc())
              .first())
    return (last.payload or {}).get("mood") if last else None

def pick_habits(db: Session, user_id: int, k: int = 3) -> List[Habit]:
    mood = recent_mood(db, user_id)
    tags_pref = DEFAULT_TAGS_BY_MOOD.get(mood, ["gratitude", "journaling", "movement"])
    # prefer matches by tag; fall back to active any
    candidates = (
        db.query(Habit)
          .join(HabitTag, isouter=True)
          .filter(Habit.active==True, Habit.deleted==False)
          .filter(HabitTag.tag.in_(tags_pref) if tags_pref else True)
          .limit(8).all()
    )
    # simple tie-breaker: ensure uniqueness and pad if needed
    seen, picked = set(), []
    for h in candidates:
        if h.id not in seen:
            picked.append(h); seen.add(h.id)
        if len(picked) == k: break
    if len(picked) < k:
        fillers = (db.query(Habit)
                     .filter(Habit.active==True, Habit.deleted==False, ~Habit.id.in_([h.id for h in picked]))
                     .limit(k - len(picked)).all())
        picked.extend(fillers)
    return picked[:k]

# Minimal rule: pick 3 active habits, avoid repeats from last 3 days, prefer easy first.
# We’ll swap this with mood-aware logic later.
def pick_habits_for_today(db: Session, user_id: str, k: int = 3) -> List[Habit]:
    recent = recent_assigned_habit_ids(db, user_id=user_id, lookback_days=3)
    q = (
        db.query(Habit)
        .filter(Habit.active == True, Habit.deleted == False)
        .filter(~Habit.id.in_(recent) if recent else True)
        .order_by(Habit.difficulty.asc(), Habit.title.asc())
        .limit(12)
    )
    candidates = q.all()
    # pad if needed
    if len(candidates) < k:
        fillers = (
            db.query(Habit)
            .filter(Habit.active == True, Habit.deleted == False)
            .order_by(Habit.difficulty.asc(), Habit.title.asc())
            .limit(k - len(candidates))
            .all()
        )
        seen = {h.id for h in candidates}
        candidates.extend([f for f in fillers if f.id not in seen])
    return candidates[:k]
