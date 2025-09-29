from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash
from app.crud.roles import get_role_by_name
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")  # <-- add this

DEFAULT_ROLE_NAME = "user"

def get(db: Session, user_id: str) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()

def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()

def get_multi(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    return db.query(User).offset(skip).limit(limit).all()

def create_user(db: Session, data: UserCreate) -> User:
    role_name = getattr(data, "role_name", None) or DEFAULT_ROLE_NAME
    role = get_role_by_name(db, role_name)
    if not role:
        role = get_role_by_name(db, DEFAULT_ROLE_NAME)
        if not role:
            raise ValueError(f"Role '{role_name}' and default role '{DEFAULT_ROLE_NAME}' not found. Seed RBAC first.")

    obj = User(
        username=data.username,
        email=data.email,
        hashed_password=get_password_hash(data.password),
        role_id=role.id
    )
    db.add(obj)
    try:
        db.commit()
        db.refresh(obj)
        return obj
    except IntegrityError as e:
        db.rollback()
        raise ValueError(f"Cannot create user (duplicate or constraint): {e.orig}")

def update(db: Session, user: User, data: UserUpdate) -> User:
    if data.username is not None:
        user.username = data.username
    if data.email is not None:
        user.email = data.email
    if data.password is not None:
        user.hashed_password = get_password_hash(data.password)
    if data.role_name is not None:
        role = get_role_by_name(db, data.role_name)
        if not role:
            raise ValueError(f"Role '{data.role_name}' not found.")
        user.role_id = role.id

    try:
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError as e:
        db.rollback()
        raise ValueError(f"Cannot update user: {e.orig}")

def delete(db: Session, user: User) -> None:
    db.delete(user)
    db.commit()

def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not pwd_context.verify(password, user.hashed_password):
        return None
    return user