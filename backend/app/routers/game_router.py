import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db, async_session
from app.config import settings
from app.schemas.game import GameCreate, GameOut, AskRequest
from app.schemas.puzzle import PuzzleFilter
from app.models.puzzle import Puzzle
from app.models.game import GameSession
from app.services.puzzle_service import get_random_puzzle
from app.services.game_service import create_game, get_game, get_puzzle_for_game, process_question, give_up, request_hint
from app.services.llm_service import search_online_puzzle

router = APIRouter(prefix="/api/games", tags=["games"])


@router.post("", response_model=GameOut)
async def new_game(body: GameCreate, db: AsyncSession = Depends(get_db)):
    puzzle = None

    if body.online:
        try:
            gen = await search_online_puzzle(body.category, body.difficulty)
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"搜索超时，请重试: {str(e)[:100]}")
        if gen.get("soup_face") in ("搜索失败，请重试", "生成失败"):
            raise HTTPException(status_code=502, detail="搜索失败，请换一个类型或难度重试")
        puzzle = Puzzle(
            soup_face=gen["soup_face"],
            soup_bottom=gen["soup_bottom"],
            difficulty=gen.get("difficulty", body.difficulty or 3),
            category=gen.get("category", body.category or "悬疑"),
            hints=[],
            source="online",
        )
        db.add(puzzle)
        await db.commit()
        await db.refresh(puzzle)
    elif body.puzzle_id:
        result = await db.execute(select(Puzzle).where(Puzzle.id == body.puzzle_id))
        puzzle = result.scalar_one_or_none()

    if puzzle is None:
        filters = PuzzleFilter(difficulty=body.difficulty, category=body.category)
        puzzle = await get_random_puzzle(db, filters)
    if puzzle is None:
        puzzle = await get_random_puzzle(db, None)
    if puzzle is None:
        raise HTTPException(status_code=404, detail="题库为空，请先导入谜题")

    game = await create_game(db, puzzle)
    return GameOut(
        id=game.id,
        puzzle_id=game.puzzle_id,
        soup_face=puzzle.soup_face,
        status=game.status,
        chat_history=game.chat_history,
        question_count=game.question_count,
        max_questions=settings.max_questions,
        remaining_questions=settings.max_questions - game.question_count,
    )


@router.get("/{game_id}", response_model=GameOut)
async def get_game_status(game_id: int, db: AsyncSession = Depends(get_db)):
    game = await get_game(db, game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="游戏不存在")
    puzzle = await get_puzzle_for_game(db, game)
    if puzzle is None:
        raise HTTPException(status_code=404, detail="谜题不存在")
    return GameOut(
        id=game.id,
        puzzle_id=game.puzzle_id,
        soup_face=puzzle.soup_face,
        status=game.status,
        chat_history=game.chat_history,
        question_count=game.question_count,
        max_questions=settings.max_questions,
        remaining_questions=settings.max_questions - game.question_count,
    )


@router.post("/{game_id}/ask")
async def ask_question(game_id: int, body: AskRequest):
    puzzle: Puzzle | None = None
    game: GameSession | None = None

    async with async_session() as db:
        game = await get_game(db, game_id)
        if game is None:
            raise HTTPException(status_code=404, detail="游戏不存在")
        if game.status != "playing":
            raise HTTPException(status_code=400, detail="游戏已结束")

        puzzle = await get_puzzle_for_game(db, game)
        if puzzle is None:
            raise HTTPException(status_code=404, detail="谜题不存在")

        async def event_stream():
            async with async_session() as write_db:
                w_game = await get_game(write_db, game_id)
                w_puzzle = await get_puzzle_for_game(write_db, w_game)
                if w_puzzle is None:
                    yield "data: " + json.dumps({"error": "谜题不存在"}) + "\n\n"
                    return
                async for chunk in process_question(write_db, w_game, w_puzzle, body.question, settings.max_questions):
                    yield "data: " + chunk + "\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("/{game_id}/hint")
async def get_hint(game_id: int, db: AsyncSession = Depends(get_db)):
    game = await get_game(db, game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="游戏不存在")
    puzzle = await get_puzzle_for_game(db, game)
    if puzzle is None:
        raise HTTPException(status_code=404, detail="谜题不存在")
    return await request_hint(db, game, puzzle)


@router.post("/{game_id}/giveup")
async def surrender(game_id: int, db: AsyncSession = Depends(get_db)):
    game = await get_game(db, game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="游戏不存在")
    puzzle = await get_puzzle_for_game(db, game)
    if puzzle is None:
        raise HTTPException(status_code=404, detail="谜题不存在")
    return await give_up(db, game, puzzle)
