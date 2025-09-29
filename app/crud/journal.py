from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import datetime
from app.core.crypto import encrypt_text, decrypt_text
from app.models.journal import JournalEntry
from app.schemas.journal import JournalCreate, JournalUpdate, normalize_tags, normalize_keywords

def create(db: Session, user_id: str, data: JournalCreate) -> JournalEntry:
    obj = JournalEntry(
        user_id=user_id,
        title=data.title,
        content_enc=encrypt_text(data.content),
        tags=normalize_tags(data.tags),
        keywords=normalize_keywords(data.keywords),
    )
    db.add(obj); db.commit(); db.refresh(obj); return obj

def get(db: Session, entry_id: str) -> Optional[JournalEntry]:
    return db.query(JournalEntry).filter(JournalEntry.id == entry_id).first()

def get_multi_by_user(
    db: Session,
    user_id: str,
    q: Optional[str] = None,
    tag: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[JournalEntry]:
    query = db.query(JournalEntry).filter(JournalEntry.user_id == user_id,
                                          JournalEntry.is_active == True)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(JournalEntry.title.like(like), JournalEntry.content.like(like)))
    if tag:
        like_tag = f"%{tag.strip().lower()}%"
        query = query.filter(JournalEntry.tags.like(like_tag))
    if date_from:
        query = query.filter(JournalEntry.created_at >= date_from)
    if date_to:
        query = query.filter(JournalEntry.created_at <= date_to)

    return query.order_by(JournalEntry.created_at.desc()).offset(skip).limit(limit).all()

def get_multi_all(
    db: Session,
    q: Optional[str] = None,
    tag: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[JournalEntry]:
    query = db.query(JournalEntry).filter(JournalEntry.is_active == True)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(JournalEntry.title.like(like), JournalEntry.content.like(like)))
    if tag:
        like_tag = f"%{tag.strip().lower()}%"
        query = query.filter(JournalEntry.tags.like(like_tag))
    if date_from:
        query = query.filter(JournalEntry.created_at >= date_from)
    if date_to:
        query = query.filter(JournalEntry.created_at <= date_to)

    return query.order_by(JournalEntry.created_at.desc()).offset(skip).limit(limit).all()

def update(db: Session, entry: JournalEntry, data: JournalUpdate) -> JournalEntry:
    if data.title is not None:
        entry.title = data.title
    if data.content is not None:
        entry.content_enc = encrypt_text(data.content)
    if data.tags is not None:
        entry.tags = normalize_tags(data.tags)
    if data.keywords is not None:
        entry.keywords = normalize_keywords(data.keywords)
    db.commit(); db.refresh(entry); return entry

def delete(db: Session, entry: JournalEntry) -> None:
    entry.is_active = False
    db.commit()

# search: prefer FULLTEXT; fallback title OR keywords LIKE
def _apply_like_journal(query, q: str, JournalEntry):
    like = f"%{q}%"
    return query.filter(
        or_(JournalEntry.title.like(like), JournalEntry.keywords.like(like))
    )

def _apply_fulltext_journal(query, q: str):
    # index over title and keywords only
    return query.filter(text("MATCH(title, keywords) AGAINST (:q IN BOOLEAN MODE)")).params(q=q)
