from __future__ import annotations
import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.workspace_manager import WorkspaceManager
from backend.routes import router

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY must be set in .env or environment variables.")

app = FastAPI(title="Domain-Agnostic RAG-Based Knowledge Retrieval Platform")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event() -> None:
    app.state.workspace_manager = WorkspaceManager()
    app.state.indexer = None
    app.state.rag_service = None


app.include_router(router)
