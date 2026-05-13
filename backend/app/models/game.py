from sqlalchemy import Column, Integer, String, JSON, DateTime, func
from app.models.puzzle import Base


class GameSession(Base):
    __tablename__ = "game_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    puzzle_id = Column(Integer, nullable=False)
    status = Column(String, default="playing")
    chat_history = Column(JSON, default=list)
    question_count = Column(Integer, default=0)
    consecutive_no_progress = Column(Integer, default=0)
    hint_count = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
    ended_at = Column(DateTime, nullable=True)
