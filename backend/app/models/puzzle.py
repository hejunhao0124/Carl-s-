from sqlalchemy import Column, Integer, String, Float, JSON, DateTime, func
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class Puzzle(Base):
    __tablename__ = "puzzles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    soup_face = Column(String, nullable=False)
    soup_bottom = Column(String, nullable=False)
    difficulty = Column(Float, default=3.0)
    category = Column(String, default="悬疑")
    hints = Column(JSON, default=list)
    source = Column(String, default="builtin")
    created_at = Column(DateTime, server_default=func.now())
