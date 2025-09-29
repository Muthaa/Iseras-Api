from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.deps import get_db, get_current_user
from app.models.user import User
from app.crud import mood as crud_mood
from app.crud import journal as crud_journal
from app.core.crypto import decrypt_text

router = APIRouter(prefix="/me", tags=["Export"])

@router.get("/export")
def export_my_data(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    moods = crud_mood.get_multi_by_user(db, current_user.id, None, None, 0, 100000)
    journals = crud_journal.get_multi_by_user(db, current_user.id, None, None, None, None, 0, 100000)

    moods_out = [
        {
            "id": m.id,
            "mood_level": m.mood_level,
            "note": m.note,
            "created_at": m.created_at.isoformat(),
            "is_active": bool(m.is_active),
        }
        for m in moods
    ]

    journals_out = []
    for j in journals:
        journals_out.append({
            "id": j.id,
            "title": j.title,
            "content": decrypt_text(getattr(j, "content_enc", None)) or "",
            "tags": (j.tags or "").split(",") if j.tags else [],
            "keywords": (j.keywords or "").split(",") if getattr(j, "keywords", None) else [],
            "created_at": j.created_at.isoformat(),
            "updated_at": j.updated_at.isoformat(),
            "is_active": bool(getattr(j, "is_active", 1)),
        })

    return {
        "user": {
            "id": current_user.id,
            "email": current_user.email,
            "username": current_user.username,
            "role_id": current_user.role_id,
        },
        "moods": moods_out,
        "journals": journals_out,
    }
