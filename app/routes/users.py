from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List
from sqlalchemy.orm import Session

from app.schemas.user import UserCreate, UserUpdate, UserOut
from app.crud import user as crud_user
from app.core.deps import get_db, require_role

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    _: None = Depends(require_role(["admin"])),
):
    try:
        return crud_user.create_user(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=List[UserOut])
def list_users(
    db: Session = Depends(get_db),
    _: None = Depends(require_role(["admin"])),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    return crud_user.get_multi(db, skip=skip, limit=limit)

@router.get("/{user_id}", response_model=UserOut)
def get_user(
    user_id: str,
    db: Session = Depends(get_db),
    _: None = Depends(require_role(["admin"])),
):
    u = crud_user.get(db, user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    return u

@router.put("/{user_id}", response_model=UserOut)
def update_user(
    user_id: str,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    _: None = Depends(require_role(["admin"])),
):
    u = crud_user.get(db, user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    try:
        return crud_user.update(db, u, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    _: None = Depends(require_role(["admin"])),
):
    u = crud_user.get(db, user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    crud_user.delete(db, u)
    return None
