from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.crypto import decrypt_text
from app.schemas.journal import split_tags, JournalOut
from app.core.deps import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.journal import JournalCreate, JournalUpdate, JournalOut
from app.crud import journal as crud_journal

router = APIRouter(prefix="/journals", tags=["Journals"])

# def to_out(obj) -> JournalOut:
#     return JournalOut.from_orm_with_tags(obj)

def to_out(obj) -> JournalOut:
    return JournalOut(
        id=obj.id,
        user_id=obj.user_id,
        title=obj.title,
        content=decrypt_text(obj.content_enc),  # <-- decrypt here
        tags=split_tags(obj.tags),
        created_at=obj.created_at,
        updated_at=obj.updated_at,
    )

# Create (current user)
@router.post("", response_model=JournalOut, status_code=status.HTTP_201_CREATED)
def create_entry(
    payload: JournalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    obj = crud_journal.create(db, current_user.id, payload)
    return to_out(obj)

# List my entries
@router.get("", response_model=List[JournalOut])
def list_my_entries(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    q: Optional[str] = Query(None, description="Search in title/content"),
    tag: Optional[str] = Query(None, description="Filter by a tag"),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    rows = crud_journal.get_multi_by_user(db, current_user.id, q, tag, date_from, date_to, skip, limit)
    return [to_out(r) for r in rows]

# Get one (owner or admin)
@router.get("/{entry_id}", response_model=JournalOut)
def get_entry(
    entry_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    obj = crud_journal.get(db, entry_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    if obj.user_id != current_user.id and (not current_user.role or current_user.role.name != "admin"):
        raise HTTPException(status_code=403, detail="Not authorized")
    return to_out(obj)

# Update (owner or admin)
@router.put("/{entry_id}", response_model=JournalOut)
def update_entry(
    entry_id: str,
    payload: JournalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    obj = crud_journal.get(db, entry_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    if obj.user_id != current_user.id and (not current_user.role or current_user.role.name != "admin"):
        raise HTTPException(status_code=403, detail="Not authorized")
    obj = crud_journal.update(db, obj, payload)
    return to_out(obj)

# Delete (owner or admin)
@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(
    entry_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    obj = crud_journal.get(db, entry_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    if obj.user_id != current_user.id and (not current_user.role or current_user.role.name != "admin"):
        raise HTTPException(status_code=403, detail="Not authorized")
    crud_journal.delete(db, obj)
    return None

# Admin: list all entries
@router.get("/admin/all", response_model=List[JournalOut])
def list_all_entries_admin(
    db: Session = Depends(get_db),
    _: User = Depends(require_role(["admin"])),
    q: Optional[str] = Query(None),
    tag: Optional[str] = Query(None),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
):
    rows = crud_journal.get_multi_all(db, q, tag, date_from, date_to, skip, limit)
    return [to_out(r) for r in rows]
