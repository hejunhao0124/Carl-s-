import random
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.puzzle import Puzzle
from app.schemas.puzzle import PuzzleFilter


async def get_random_puzzle(db: AsyncSession, filters: PuzzleFilter | None = None) -> Puzzle | None:
    stmt = select(Puzzle)
    if filters:
        if filters.difficulty is not None:
            diff = float(filters.difficulty)
            stmt = stmt.where(Puzzle.difficulty.between(max(1, diff - 0.5), min(5, diff + 0.5)))
        if filters.category is not None:
            stmt = stmt.where(Puzzle.category == filters.category)

    result = await db.execute(stmt)
    puzzles = result.scalars().all()
    if not puzzles:
        return None
    return random.choice(puzzles)


async def search_puzzles_online(category: str | None, difficulty: float | None) -> list[dict]:
    try:
        from duckduckgo_search import DDGS
        query = "海龟汤 "
        if category:
            query += category + " "
        if difficulty is not None:
            labels = {1: "简单", 2: "较简单", 3: "中等", 4: "较难", 5: "困难"}
            query += labels.get(round(difficulty), "") + " "
        query += "汤面 汤底"

        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=5):
                results.append({
                    "title": r.get("title", ""),
                    "body": r.get("body", ""),
                    "href": r.get("href", ""),
                })
        return results
    except Exception:
        return []


async def count_puzzles(db: AsyncSession) -> int:
    result = await db.execute(select(func.count(Puzzle.id)))
    return result.scalar() or 0


async def seed_puzzles(db: AsyncSession, puzzles_data: list[dict]):
    for p in puzzles_data:
        puzzle = Puzzle(
            soup_face=p["soup_face"],
            soup_bottom=p["soup_bottom"],
            difficulty=p.get("difficulty", 3.0),
            category=p.get("category", "悬疑"),
            hints=p.get("hints", []),
            source=p.get("source", "builtin"),
        )
        db.add(puzzle)
    await db.commit()
