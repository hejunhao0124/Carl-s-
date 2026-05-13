from pydantic import BaseModel


class GameCreate(BaseModel):
    difficulty: float | None = None
    category: str | None = None
    puzzle_id: int | None = None
    online: bool = False


class GameOut(BaseModel):
    id: int
    puzzle_id: int
    soup_face: str
    status: str
    chat_history: list[dict]
    question_count: int
    max_questions: int
    remaining_questions: int

    model_config = {"from_attributes": True}


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    judgment: str
    hint: str | None = None
    soup_bottom: str | None = None
    game_status: str
    question_count: int
    remaining_questions: int
