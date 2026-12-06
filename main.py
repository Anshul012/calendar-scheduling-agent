
from fastapi import FastAPI
from api.meeting import router as meeting_router
from api.agent import router as agent_router
from api.meeting_user_mapping import router as meeting_user_mapping_router
from api.auth import router as auth_router

app = FastAPI()

app.include_router(meeting_router)
app.include_router(agent_router)
app.include_router(meeting_user_mapping_router)
app.include_router(auth_router)