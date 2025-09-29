# app/crud/roles.py
from sqlalchemy.orm import Session
from app.models.role import Role
from typing import List, Optional, Dict

# def get_role_by_name(db: Session, name: str):
#     return db.query(Role).filter(Role.name == name).first()

def get_role_by_name(db: Session, name: str) -> Optional[Role]:
    return db.query(Role).filter_by(name=name).first()
