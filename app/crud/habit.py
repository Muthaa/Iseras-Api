from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import date
from app.models.habit import Habit, HabitTag, UserHabit, HabitCompletion
from app.models.event import Event

def create_habit(db: Session, *, code: str, title: str, description: str, difficulty: str, tags: List[str]):
    habit = Habit(code=code, title=title, description=description, difficulty=difficulty, active=True, deleted=False)
    db.add(habit); db.flush()
    for t in tags:
        db.add(HabitTag(habit_id=habit.id, tag=t))
    db.commit(); db.refresh(habit)
    return habit

def list_active_habits(db: Session, *, tag: Optional[str] = None) -> List[Habit]:
    q = db.query(Habit).filter(Habit.active == True, Habit.deleted == False)
    if tag:
        q = q.join(HabitTag).filter(HabitTag.tag == tag)
    return q.order_by(Habit.difficulty.asc(), Habit.title.asc()).all()

def upsert_user_assignment(db: Session, *, user_id: int, habit_ids: List[int], day: date):
    existing = db.query(UserHabit).filter(UserHabit.user_id == user_id, UserHabit.assigned_for == day).all()
    have = {uh.habit_id for uh in existing}
    for hid in habit_ids:
        if hid not in have:
            db.add(UserHabit(user_id=user_id, habit_id=hid, assigned_for=day))
    db.commit()
    return db.query(UserHabit).filter(UserHabit.user_id==user_id, UserHabit.assigned_for==day).all()

def mark_completed(db: Session, *, user_habit_id: int, note: Optional[str]=None):
    uh = db.query(UserHabit).get(user_habit_id)
    if not uh: return None
    if uh.completed: return uh
    uh.completed = True
    from datetime import datetime
    uh.completed_at = datetime.utcnow()
    db.add(HabitCompletion(user_id=uh.user_id, habit_id=uh.habit_id, note=note))
    db.add(Event(user_id=uh.user_id, type="habit_done", payload={"habit_id": uh.habit_id}))
    db.commit(); db.refresh(uh)
    return uh
