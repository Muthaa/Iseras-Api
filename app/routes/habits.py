from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_current_user  # your existing deps
from app.schemas.habit import HabitOut, HabitCreate, HabitUpdate, UserHabitOut, HabitCompleteIn
from app.crud import habits as crud
from app.services.behavior import pick_habits_for_today
from datetime import datetime

today = datetime.utcnow().date()

router = APIRouter(prefix="/habits", tags=["habits"])

# ---------- Catalog ----------
@router.get("/", response_model=List[HabitOut])
def list_habits(tag: Optional[str] = None,
                db: Session = Depends(get_db),
                user=Depends(get_current_user)):
    habits = crud.list_active_habits(db, tag=tag)
    # flatten tags
    out = []
    for h in habits:
        out.append(HabitOut.model_validate({
            "id": h.id,
            "code": h.code,
            "title": h.title,
            "description": h.description,
            "difficulty": h.difficulty,
            "active": h.active,
            "tags": [t.tag for t in (h.tags or [])],
        }))
    return out

@router.post("/", response_model=HabitOut, status_code=status.HTTP_201_CREATED)
def create_habit(body: HabitCreate,
                 db: Session = Depends(get_db),
                 user=Depends(get_current_user)):
    # require admin (or a specific permission in your RBAC)
    if getattr(user, "role_id", None) is None or getattr(user, "role", None) is None or user.role.name not in {"admin"}:
        raise HTTPException(status_code=403, detail="Admin only")
    h = crud.create_habit(db,
                          code=body.code,
                          title=body.title,
                          description=body.description,
                          difficulty=body.difficulty,
                          tags=body.tags)
    return HabitOut.model_validate({
        "id": h.id,
        "code": h.code,
        "title": h.title,
        "description": h.description,
        "difficulty": h.difficulty,
        "active": h.active,
        "tags": [t.tag for t in (h.tags or [])],
    })

@router.put("/{habit_id}", response_model=HabitOut)
def update_habit(habit_id: int, body: HabitUpdate,
                 db: Session = Depends(get_db),
                 user=Depends(get_current_user)):
    if getattr(user, "role", None) is None or user.role.name not in {"admin"}:
        raise HTTPException(status_code=403, detail="Admin only")
    h = crud.get_habit(db, habit_id)
    if not h or h.deleted:
        raise HTTPException(status_code=404, detail="Not found")
    h = crud.update_habit(db, h,
                          title=body.title,
                          description=body.description,
                          difficulty=body.difficulty,
                          active=body.active,
                          tags=body.tags)
    return HabitOut.model_validate({
        "id": h.id,
        "code": h.code,
        "title": h.title,
        "description": h.description,
        "difficulty": h.difficulty,
        "active": h.active,
        "tags": [t.tag for t in (h.tags or [])],
    })

@router.delete("/{habit_id}", status_code=204)
def delete_habit(habit_id: int,
                 db: Session = Depends(get_db),
                 user=Depends(get_current_user)):
    if getattr(user, "role", None) is None or user.role.name not in {"admin"}:
        raise HTTPException(status_code=403, detail="Admin only")
    h = crud.get_habit(db, habit_id)
    if not h or h.deleted:
        raise HTTPException(status_code=404, detail="Not found")
    crud.soft_delete_habit(db, h)
    return None

# ---------- Assignments ----------
@router.get("/today", response_model=List[UserHabitOut])
def get_today(db: Session = Depends(get_db),
              user=Depends(get_current_user)):
    today = datetime.utcnow().date()
    assigned = crud.get_user_assignments_for(db, user_id=user.id, day=today)
    if not assigned:
        picked = pick_habits_for_today(db, user_id=user.id, k=3)
        assigned = crud.upsert_assignments_for_today(
            db, user_id=user.id, habit_ids=[h.id for h in picked], day=today
        )
    return [UserHabitOut.model_validate(uh) for uh in assigned]

@router.post("/{user_habit_id}/complete", response_model=UserHabitOut)
def complete(user_habit_id: int,
             body: HabitCompleteIn,
             db: Session = Depends(get_db),
             user=Depends(get_current_user)):
    uh = crud.mark_completed(db, user_habit_id=user_habit_id, user_id=user.id, note=body.note)
    if not uh:
        raise HTTPException(status_code=404, detail="Not found")
    return UserHabitOut.model_validate(uh)
