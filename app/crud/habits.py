from datetime import date, datetime, timedelta
from typing import List, Optional, Sequence

from sqlalchemy import and_, not_, select
from sqlalchemy.orm import Session

from app.models.habit import Habit, HabitTag, UserHabit, HabitCompletion
from app.models.event import Event

# ---------- Catalog ----------
def create_habit(
    db: Session, *, code: str, title: str, description: str, difficulty: str, tags: List[str]
) -> Habit:
    habit = Habit(code=code, title=title, description=description,
                  difficulty=difficulty, active=True, deleted=False)
    db.add(habit)
    db.flush()
    for t in set(tags or []):
        db.add(HabitTag(habit_id=habit.id, tag=t))
    db.commit()
    db.refresh(habit)
    return habit

def get_habit(db: Session, habit_id: int) -> Optional[Habit]:
    return db.get(Habit, habit_id)

def update_habit(db: Session, habit: Habit, *, title=None, description=None, difficulty=None, active=None, tags=None) -> Habit:
    if title is not None: habit.title = title
    if description is not None: habit.description = description
    if difficulty is not None: habit.difficulty = difficulty
    if active is not None: habit.active = active
    if tags is not None:
        # replace tags idempotently
        habit.tags.clear()
        for t in set(tags):
            habit.tags.append(HabitTag(tag=t))
    db.commit()
    db.refresh(habit)
    return habit

def soft_delete_habit(db: Session, habit: Habit):
    habit.deleted = True
    db.commit()

def list_active_habits(db: Session, *, tag: Optional[str] = None) -> List[Habit]:
    q = db.query(Habit).filter(Habit.active == True, Habit.deleted == False)
    if tag:
        q = q.join(HabitTag).filter(HabitTag.tag == tag)
    return q.order_by(Habit.difficulty.asc(), Habit.title.asc()).all()

# ---------- Assignments ----------
def get_user_assignments_for(db: Session, *, user_id: str, day: date) -> List[UserHabit]:
    return (
        db.query(UserHabit)
        .filter(UserHabit.user_id == user_id, UserHabit.assigned_for == day)
        .order_by(UserHabit.id.asc())
        .all()
    )

def upsert_assignments_for_today(
    db: Session, *, user_id: str, habit_ids: Sequence[int], day: date
) -> List[UserHabit]:
    existing = get_user_assignments_for(db, user_id=user_id, day=day)
    existing_ids = {uh.habit_id for uh in existing}
    # insert missing
    created = []
    for hid in habit_ids:
        if hid not in existing_ids:
            created_uh = UserHabit(user_id=user_id, habit_id=hid, assigned_for=day)
            db.add(created_uh)
            created.append(created_uh)
    db.commit()
    if created:
        for c in created:
            db.refresh(c)
    # return fresh list
    return get_user_assignments_for(db, user_id=user_id, day=day)

def recent_assigned_habit_ids(db: Session, *, user_id: str, lookback_days: int = 3) -> set[int]:
    since = date.today() - timedelta(days=lookback_days)
    rows = (
        db.query(UserHabit.habit_id)
        .filter(UserHabit.user_id == user_id, UserHabit.assigned_for >= since)
        .all()
    )
    return {hid for (hid,) in rows}

# ---------- Completions ----------
def mark_completed(db: Session, *, user_habit_id: int, user_id: str, note: Optional[str] = None) -> Optional[UserHabit]:
    uh = db.get(UserHabit, user_habit_id)
    if not uh or uh.user_id != user_id:
        return None
    if uh.completed:
        return uh
    uh.completed = True
    uh.completed_at = datetime.utcnow()
    db.add(HabitCompletion(user_id=user_id, habit_id=uh.habit_id, note=note))
    db.add(Event(user_id=user_id, type="habit_done", payload={"habit_id": uh.habit_id}))
    db.commit()
    db.refresh(uh)
    return uh
