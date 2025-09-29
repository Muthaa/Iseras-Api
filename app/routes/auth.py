from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas.user import UserCreate, UserOut
from app.crud.user import get_user_by_email, create_user, authenticate_user
from app.db.session import SessionLocal
from app.crud.user import get_user_by_email, get_user_by_username, create_user
from fastapi.security import OAuth2PasswordRequestForm
from app.core.security import create_access_token
from app.schemas.user import Token, UserBase
from app.core.deps import get_db, get_current_user
from app.models.user import User
from typing import List, Optional, Dict
from app.schemas.user import UserRead
from app.core.deps import require_role
from app.schemas.user import UserOut

router = APIRouter(prefix="/auth", tags=["Auth"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/signup", response_model=UserOut)
def signup(user: UserCreate, db: Session = Depends(get_db)):
    if get_user_by_email(db, user.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    if get_user_by_username(db, user.username):
        raise HTTPException(status_code=400, detail="Username already taken")
    return create_user(db, user)

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token(data={"sub": user.id})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
    }

@router.get("/me", response_model=UserOut)
def me(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Make sure UserOut doesn’t expose role relationship directly as object.
    return UserOut.model_validate({
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "role_id": current_user.role_id,
        "created_at": current_user.created_at,
    })

@router.get("/users", response_model=List[UserRead])
def get_all_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    users = db.query(User).all()
    return [
        UserRead(
            id=u.id,
            username=u.username,
            email=u.email,
            role_id=u.role_id,
            role=u.role.name if u.role else None,
            created_at=u.created_at,
        )
        for u in users
    ]
