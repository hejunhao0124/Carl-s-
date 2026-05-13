from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.puzzle import Puzzle
from app.services.puzzle_service import get_random_puzzle, search_puzzles_online, count_puzzles
from app.schemas.puzzle import PuzzleOut, PuzzleListItem, PuzzleFilter

router = APIRouter(prefix="/api/puzzles", tags=["puzzles"])


@router.get("/random", response_model=PuzzleOut)
async def random_puzzle(
    difficulty: float | None = Query(None, ge=1, le=5),
    category: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    filters = PuzzleFilter(difficulty=difficulty, category=category)
    puzzle = await get_random_puzzle(db, filters)
    if puzzle is None:
        total = await count_puzzles(db)
        puzzle = await get_random_puzzle(db, None)
        if puzzle is None:
            return {"id": 0, "soup_face": "题库为空，请联系管理员。", "difficulty": 3, "category": "悬疑", "source": "fallback"}
    return puzzle


@router.get("/search")
async def search_online(
    category: str | None = Query(None),
    difficulty: float | None = Query(None, ge=1, le=5),
):
    results = await search_puzzles_online(category, difficulty)
    return {"results": results, "count": len(results)}


@router.get("", response_model=list[PuzzleListItem])
async def list_puzzles(
    category: str | None = Query(None),
    difficulty: float | None = Query(None, ge=1, le=5),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Puzzle)
    if category:
        stmt = stmt.where(Puzzle.category == category)
    if difficulty is not None:
        stmt = stmt.where(Puzzle.difficulty.between(max(1, difficulty - 0.5), min(5, difficulty + 0.5)))
    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/count")
async def puzzle_count(db: AsyncSession = Depends(get_db)):
    total = await count_puzzles(db)
    return {"count": total}
