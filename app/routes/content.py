from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.content import ContentCreate, ContentUpdate, ContentOut
from app.crud import content as crud_content

router = APIRouter(prefix="/content", tags=["Content"])

def to_out(o) -> ContentOut:
    return ContentOut.from_orm_with_tags(o)

# ---------- Public ----------
@router.get("", response_model=List[ContentOut])
def list_content_public(
    db: Session = Depends(get_db),
    q: Optional[str] = Query(None),
    tag: Optional[str] = Query(None),
    audience: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    rows = crud_content.get_multi_public(db, q=q, tag=tag, audience=audience, skip=skip, limit=limit)
    return [to_out(r) for r in rows]

@router.get("/{content_id}", response_model=ContentOut)
def get_content_public(
    content_id: str,
    db: Session = Depends(get_db),
):
    obj = crud_content.get(db, content_id)
    if not obj or obj.status != "published":
        raise HTTPException(status_code=404, detail="Content not found")
    return to_out(obj)

# ---------- Admin ----------
@router.post("", response_model=ContentOut, status_code=status.HTTP_201_CREATED)
def create_content_admin(
    payload: ContentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"])),
):
    obj = crud_content.create(db, current_user.id if current_user else None, payload)
    return to_out(obj)

@router.get("/admin/all", response_model=List[ContentOut])
def list_content_admin(
    db: Session = Depends(get_db),
    _: User = Depends(require_role(["admin"])),
    q: Optional[str] = Query(None),
    tag: Optional[str] = Query(None),
    status: Optional[str] = Query(None, pattern="^(draft|published)$"),
    audience: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
):
    rows = crud_content.get_multi_admin(db, q=q, tag=tag, status=status, audience=audience, skip=skip, limit=limit)
    return [to_out(r) for r in rows]

@router.put("/{content_id}", response_model=ContentOut)
def update_content_admin(
    content_id: str,
    payload: ContentUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(["admin"])),
):
    obj = crud_content.get(db, content_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Content not found")
    obj = crud_content.update(db, obj, payload)
    return to_out(obj)

@router.delete("/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_content_admin(
    content_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(["admin"])),
):
    obj = crud_content.get(db, content_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Content not found")
    crud_content.delete(db, obj)
    return None
