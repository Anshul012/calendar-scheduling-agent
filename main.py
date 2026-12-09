from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from api.agent import router as agent_router
from api.meeting import router as meeting_router
from api.user import router as user_router
from core.config import PROJECT_ROOT
from database.migrations import run_migrations

templates = Jinja2Templates(directory=PROJECT_ROOT / "web" / "templates")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    run_migrations()
    yield


app = FastAPI(
    title="Calendar Scheduling Agent (No Login)",
    lifespan=lifespan
)
app.mount(
    "/static",
    StaticFiles(directory=PROJECT_ROOT / "web" / "static"),
    name="static"
)


@app.get("/", tags=["Frontend"])
@app.get("/chat", tags=["Frontend"])
async def chat_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="chat.html",
        context={}
    )


app.include_router(meeting_router)
app.include_router(agent_router)
app.include_router(user_router)
