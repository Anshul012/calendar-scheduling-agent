
from fastapi import FastAPI
from api.meeting import router as meeting_router

app = FastAPI()

app.include_router(meeting_router)
