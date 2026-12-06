
from fastapi import FastAPI
from api.meeting import router as meeting_router
from api.agent import router as agent_router

app = FastAPI()

app.include_router(meeting_router)
app.include_router(agent_router)