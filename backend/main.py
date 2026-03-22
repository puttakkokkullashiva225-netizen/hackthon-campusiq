from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import os

from routers import auth, academic, admin, chat, notes, career, wellbeing, studyplan
from services.scheduler import start_scheduler

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield

app = FastAPI(
    title="CampusIQ API",
    description="Your Smart Campus Backend",
    version="1.0.0",
    lifespan=lifespan
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,       prefix="/auth",      tags=["Auth"])
app.include_router(academic.router,   prefix="/academic",  tags=["Academic"])
app.include_router(admin.router,      prefix="/admin",     tags=["Admin"])
app.include_router(chat.router,       prefix="/chat",      tags=["Chat"])
app.include_router(notes.router,      prefix="/notes",     tags=["Notes"])
app.include_router(career.router,     prefix="/career",    tags=["Career"])
app.include_router(wellbeing.router,  prefix="/wellbeing", tags=["Wellbeing"])
app.include_router(studyplan.router,  prefix="/studyplan", tags=["Study Plan"])

@app.get("/")
def root():
    return {"message": "CampusIQ API is running"}