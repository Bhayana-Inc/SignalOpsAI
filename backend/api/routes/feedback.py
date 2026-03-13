"""Feedback API endpoints"""

from fastapi import APIRouter, HTTPException
from api.models.schemas import FeedbackRequest, FeedbackResponse
from datetime import datetime
import logging
import json
from pathlib import Path

logger = logging.getLogger(__name__)

router = APIRouter()

# Simple file-based feedback storage for MVP
FEEDBACK_FILE = Path("data/feedback.jsonl")

@router.post("/", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest):
    """
    Submit feedback on a response
    
    Collects user ratings, corrections, and source selections
    for continuous improvement
    """
    try:
        # Create feedback record
        feedback_record = {
            "response_id": request.response_id,
            "helpful": request.helpful,
            "corrections": request.corrections,
            "selected_sources": request.selected_sources,
            "rating": request.rating,
            "timestamp": datetime.now().isoformat()
        }
        
        # Append to feedback file
        FEEDBACK_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(FEEDBACK_FILE, 'a') as f:
            f.write(json.dumps(feedback_record) + '\n')
        
        logger.info(f"Recorded feedback for response {request.response_id}")
        
        return FeedbackResponse(
            status="success",
            message="Feedback recorded successfully"
        )
    
    except Exception as e:
        logger.error(f"Error recording feedback: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_feedback_stats():
    """Get aggregated feedback statistics"""
    if not FEEDBACK_FILE.exists():
        return {
            "total_feedback": 0,
            "helpful_percentage": 0,
            "average_rating": 0
        }
    
    try:
        feedback_records = []
        with open(FEEDBACK_FILE, 'r') as f:
            for line in f:
                feedback_records.append(json.loads(line))
        
        total = len(feedback_records)
        helpful = sum(1 for r in feedback_records if r.get('helpful', False))
        ratings = [r['rating'] for r in feedback_records if r.get('rating')]
        
        return {
            "total_feedback": total,
            "helpful_percentage": (helpful / total * 100) if total > 0 else 0,
            "average_rating": sum(ratings) / len(ratings) if ratings else 0,
            "total_ratings": len(ratings)
        }
    
    except Exception as e:
        logger.error(f"Error calculating feedback stats: {e}")
        return {"error": str(e)}
