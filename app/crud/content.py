from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import datetime

from app.models.content import Content
from app.schemas.content import ContentCreate, ContentUpdate, normalize_tags

def create(db: Session, author_id: Optional[str], data: ContentCreate) -> Content:
    obj = Content(
        author_id=author_id,
        title=data.title,
        summary=data.summary,
        body=data.body,
        tags=normalize_tags(data.tags),
        status=data.status,
        audience=data.audience,
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def get(db: Session, content_id: str) -> Optional[Content]:
    return db.query(Content).filter(Content.id == content_id).first()

def get_multi_public(
    db: Session,
    q: Optional[str] = None,
    tag: Optional[str] = None,
    audience: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
) -> List[Content]:
    query = db.query(Content).filter(Content.status == "published")
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Content.title.like(like), Content.summary.like(like), Content.body.like(like)))
    if tag:
        like_tag = f"%{tag.strip().lower()}%"
        query = query.filter(Content.tags.like(like_tag))
    if audience:
        query = query.filter(Content.audience == audience)
    return query.order_by(Content.created_at.desc()).offset(skip).limit(limit).all()

def get_multi_admin(
    db: Session,
    q: Optional[str] = None,
    tag: Optional[str] = None,
    status: Optional[str] = None,
    audience: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[Content]:
    query = db.query(Content)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Content.title.like(like), Content.summary.like(like), Content.body.like(like)))
    if tag:
        like_tag = f"%{tag.strip().lower()}%"
        query = query.filter(Content.tags.like(like_tag))
    if status:
        query = query.filter(Content.status == status)
    if audience:
        query = query.filter(Content.audience == audience)
    return query.order_by(Content.created_at.desc()).offset(skip).limit(limit).all()

def update(db: Session, obj: Content, data: ContentUpdate) -> Content:
    if data.title is not None:
        obj.title = data.title
    if data.summary is not None:
        obj.summary = data.summary
    if data.body is not None:
        obj.body = data.body
    if data.tags is not None:
        obj.tags = normalize_tags(data.tags)
    if data.status is not None:
        obj.status = data.status
    if data.audience is not None:
        obj.audience = data.audience
    db.commit()
    db.refresh(obj)
    return obj

def delete(db: Session, obj: Content) -> None:
    db.delete(obj)
    db.commit()
