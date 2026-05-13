from pydantic import BaseModel


class PuzzleOut(BaseModel):
    id: int
    soup_face: str
    difficulty: float
    category: str
    source: str

    model_config = {"from_attributes": True}


class PuzzleListItem(BaseModel):
    id: int
    soup_face: str
    difficulty: float
    category: str

    model_config = {"from_attributes": True}


class PuzzleFilter(BaseModel):
    difficulty: float | None = None
    category: str | None = None
