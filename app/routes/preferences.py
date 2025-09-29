from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.preferences import PreferencesIn, PreferencesOut
from app.crud import preferences as crud_prefs

router = APIRouter(prefix="/me/preferences", tags=["Preferences"])

@router.get("", response_model=PreferencesOut)
def read_my_prefs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    obj = crud_prefs.get_by_user(db, current_user.id)
    if not obj:
        # create with defaults on first read
        obj = crud_prefs.upsert(db, current_user.id, PreferencesIn())
    return obj

@router.put("", response_model=PreferencesOut)
def update_my_prefs(
    payload: PreferencesIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    obj = crud_prefs.upsert(db, current_user.id, payload)
    return obj
