from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from api.routes import chat, suggestions, summaries, feedback, evaluation
from config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    logger.info("Starting SignalOps AI backend...")
    logger.info(f"LLM Provider: {settings.LLM_PROVIDER}")
    logger.info(f"Model: {settings.LLM_MODEL}")
    yield
    logger.info("Shutting down SignalOps AI backend...")

app = FastAPI(
    title="SignalOps AI",
    description="AI Copilot for Incident Response and Operations",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(suggestions.router, prefix="/api/suggestions", tags=["suggestions"])
app.include_router(summaries.router, prefix="/api/summaries", tags=["summaries"])
app.include_router(feedback.router, prefix="/api/feedback", tags=["feedback"])
app.include_router(evaluation.router, prefix="/api/eval", tags=["evaluation"])

@app.get("/")
async def root():
    return {
        "message": "SignalOps AI API",
        "version": "1.0.0",
        "status": "operational"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
