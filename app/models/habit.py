# app/models/habit.py
from sqlalchemy import Column, Integer, String, Text, Enum, Boolean, DateTime, Date, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.mysql import CHAR
from app.models.base import Base
from sqlalchemy.orm import relationship

class Habit(Base):
    __tablename__ = "habits"
    id = Column(Integer, primary_key=True, autoincrement=True)     # INTEGER PK
    code = Column(String(64), unique=True, nullable=False)
    title = Column(String(160), nullable=False)
    description = Column(Text, nullable=False)
    difficulty = Column(Enum("easy", "medium", "hard", name="habit_difficulty"), nullable=False, default="easy")
    active = Column(Boolean, default=True, nullable=False)
    deleted = Column(Boolean, default=False, nullable=False)

    tags = relationship("HabitTag", back_populates="habit", cascade="all, delete-orphan")

class HabitTag(Base):
    __tablename__ = "habit_tags"
    habit_id = Column(Integer, ForeignKey("habits.id", ondelete="CASCADE"), primary_key=True)
    tag = Column(String(64), primary_key=True)
    habit = relationship("Habit", back_populates="tags")

# AFTER (correct)
class UserHabit(Base):
    __tablename__ = "user_habits"
    id = Column(Integer, primary_key=True, autoincrement=True)  # ← let MySQL assign
    user_id = Column(CHAR(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    habit_id = Column(Integer, ForeignKey("habits.id", ondelete="CASCADE"), nullable=False, index=True)
    assigned_for = Column(Date, nullable=False, index=True)
    completed = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    streak_after = Column(Integer, nullable=True)  # ← align with migration
    __table_args__ = (UniqueConstraint("user_id", "habit_id", "assigned_for", name="uq_user_habit_day"),)

class HabitCompletion(Base):
    __tablename__ = "habit_completions"
    id = Column(Integer, primary_key=True, autoincrement=True)  # ← let MySQL assign
    user_id = Column(CHAR(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    habit_id = Column(Integer, ForeignKey("habits.id", ondelete="SET NULL"))
    completed_at = Column(DateTime)
    note = Column(String(240))
