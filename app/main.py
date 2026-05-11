from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.realtime import create_realtime_session
from app.tools import run_tool

app = FastAPI(title="Realtime Audio AI Agent", version="0.1.0")
app.mount("/static", StaticFiles(directory="web"), name="static")


class SessionRequest(BaseModel):
    mode: str = "agent"  # agent | translate | transcribe
    target_language: str = "English"


class ToolRequest(BaseModel):
    name: str
    arguments: dict[str, Any]


@app.get("/")
async def index() -> FileResponse:
    return FileResponse("web/index.html")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/session")
async def session(req: SessionRequest) -> dict[str, Any]:
    if req.mode not in {"agent", "translate", "transcribe"}:
        raise HTTPException(status_code=400, detail="mode must be agent, translate, or transcribe")
    return await create_realtime_session(req.mode, req.target_language)


@app.post("/tools")
async def tools(req: ToolRequest) -> dict[str, Any]:
    try:
        return await run_tool(req.name, req.arguments)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
