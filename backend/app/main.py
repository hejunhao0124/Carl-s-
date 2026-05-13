from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.database import init_db
from app.routers import puzzle_router, game_router
from app.services.puzzle_service import seed_puzzles, count_puzzles
from app.database import async_session
import json
from pathlib import Path

STATIC_DIR = Path(__file__).parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    async with async_session() as db:
        count = await count_puzzles(db)
        if count == 0:
            seed_path = Path(__file__).parent.parent / "data" / "seed_puzzles.json"
            if seed_path.exists():
                with open(seed_path, "r", encoding="utf-8") as f:
                    puzzles = json.load(f)
                await seed_puzzles(db, puzzles)
    yield


app = FastAPI(title="海龟汤游戏", version="0.2.0", lifespan=lifespan)

app.include_router(puzzle_router.router)
app.include_router(game_router.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "海龟汤游戏"}


# Serve frontend static files in production
if STATIC_DIR.exists():
    app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str, request: Request):
        path = STATIC_DIR / full_path
        if path.exists() and path.is_file():
            return FileResponse(path)
        return FileResponse(STATIC_DIR / "index.html")
else:
    # Dev mode: allow CORS for Vite dev server
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
