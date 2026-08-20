from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import Base, engine
from app import models
from app.routes.documents import router as documents_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Document Reader API",
    description="AI-powered document reading and question answering API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url,
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents_router)

@app.get("/")
def root():
    return {
        "message": "AI Document Reader API",
        "status": "running"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }