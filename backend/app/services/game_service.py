import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.game import GameSession
from app.models.puzzle import Puzzle
from app.services.llm_service import ask_llm_stream, parse_judgment, ask_hint


def _build_progress(chat_history: list[dict]) -> str:
    """Extract all correct deductions the player has made."""
    correct = []
    for i, msg in enumerate(chat_history):
        if msg["role"] == "user" and i + 1 < len(chat_history):
            next_msg = chat_history[i + 1]
            if next_msg.get("role") == "assistant" and next_msg.get("content") == "是":
                correct.append(msg["content"])
    if not correct:
        return ""
    lines = "\n".join(f"- {c}" for c in correct)
    return f"玩家之前已确认正确的事实（仅供参考，不代表玩家已理解全貌）：\n{lines}"


async def create_game(db: AsyncSession, puzzle: Puzzle) -> GameSession:
    game = GameSession(
        puzzle_id=puzzle.id,
        status="playing",
        chat_history=[],
        question_count=0,
        consecutive_no_progress=0,
    )
    db.add(game)
    await db.commit()
    await db.refresh(game)
    return game


async def get_game(db: AsyncSession, game_id: int) -> GameSession | None:
    result = await db.execute(select(GameSession).where(GameSession.id == game_id))
    return result.scalar_one_or_none()


async def get_puzzle_for_game(db: AsyncSession, game: GameSession) -> Puzzle | None:
    result = await db.execute(select(Puzzle).where(Puzzle.id == game.puzzle_id))
    return result.scalar_one_or_none()


def _no_progress(judgment: str) -> bool:
    return judgment in ("不是", "不重要")


def _is_off_topic(question: str) -> bool:
    """Only these are truly not about the puzzle."""
    off_topic = (
        "天气", "下雨", "刮风", "下雪", "晴天", "阴天",
        "几点", "几号", "星期", "日期", "时间",
        "你叫什么", "你是谁", "你多大了", "你是什么",
        "吃了吗", "吃了什么", "吃了没",
    )
    for w in off_topic:
        if w in question:
            return True
    # Question explicitly asks about the host, not the story
    if question.startswith("你") and ("谁" in question or "什么" in question or "吗" in question):
        return True
    return False


def _overlaps_story(question: str, soup_face: str) -> bool:
    """A question in a puzzle game is about the story unless proven off-topic."""
    # If it's clearly off-topic, allow '不重要'
    if _is_off_topic(question):
        return False
    # Everything else is about the story
    return True


async def process_question(db: AsyncSession, game: GameSession, puzzle: Puzzle,
                           question: str, max_questions: int):
    if game.status != "playing":
        yield json.dumps({"error": "游戏已结束"})
        return

    if game.question_count >= max_questions:
        yield json.dumps({"error": "已达提问上限"})
        return

    progress = _build_progress(game.chat_history)

    full_text = ""
    async for token in ask_llm_stream(
        puzzle.soup_face, puzzle.soup_bottom, puzzle.category,
        puzzle.difficulty, question, game.chat_history, progress
    ):
        full_text += token
        yield json.dumps({"token": token})

    result = parse_judgment(full_text)
    judgment = result.get("judgment", "不重要")
    hint = result.get("hint")
    soup_bottom = result.get("soup_bottom")

    # Hard fix: if LLM says "不重要" but question overlaps with soup_face, force "不是"
    if judgment == "不重要" and _overlaps_story(question, puzzle.soup_face):
        judgment = "不是"

    # When player asks for hint, show hint text instead of "提示请求"
    assistant_content = hint if (judgment == "提示请求" and hint) else judgment

    game.question_count += 1
    game.chat_history = game.chat_history + [
        {"role": "user", "content": question},
        {"role": "assistant", "content": assistant_content},
    ]

    if _no_progress(judgment) and judgment != "提示请求":
        game.consecutive_no_progress += 1
    elif judgment != "提示请求":
        game.consecutive_no_progress = 0

    if judgment == "猜对":
        game.status = "solved"
        if not soup_bottom:
            soup_bottom = puzzle.soup_bottom
    elif game.question_count >= max_questions:
        game.status = "gave_up"

    await db.commit()

    yield json.dumps({
        "done": True,
        "judgment": judgment,
        "hint": hint,
        "soup_bottom": soup_bottom,
        "game_status": game.status,
        "question_count": game.question_count,
        "remaining_questions": max_questions - game.question_count,
    })


async def give_up(db: AsyncSession, game: GameSession, puzzle: Puzzle) -> dict:
    game.status = "gave_up"
    await db.commit()
    return {
        "soup_bottom": puzzle.soup_bottom,
        "game_status": "gave_up",
    }


async def request_hint(db: AsyncSession, game: GameSession, puzzle: Puzzle) -> dict:
    game.hint_count += 1

    previous_hints = [
        msg["content"]
        for msg in game.chat_history
        if msg["role"] == "assistant" and len(msg.get("content", "")) > 5
        and "是" not in msg["content"] and "不是" not in msg["content"]
    ]

    hint = await ask_hint(puzzle.soup_face, puzzle.soup_bottom, game.chat_history, previous_hints)

    if hint:
        game.chat_history = game.chat_history + [
            {"role": "assistant", "content": hint}
        ]

    await db.commit()
    return {"hint": hint}
