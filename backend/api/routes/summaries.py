"""Summaries API endpoints"""

from fastapi import APIRouter, HTTPException
from api.models.schemas import SummaryRequest, SummaryResponse
from agents.llm_client import llm_client
from agents.prompts import build_summary_prompt
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Mock incident data store (in production, use database)
MOCK_INCIDENTS = {
    "INC-001": {
        "title": "API Gateway 502 Errors",
        "description": "Users experiencing 502 errors when accessing the API gateway",
        "affected_services": ["api-gateway", "auth-service"],
        "severity": "P1",
        "status": "resolved",
        "timeline": [
            {"timestamp": "2024-03-12 14:23", "description": "First reports of 502 errors"},
            {"timestamp": "2024-03-12 14:25", "description": "Incident declared, team assembled"},
            {"timestamp": "2024-03-12 14:30", "description": "Identified recent deployment to auth-service"},
            {"timestamp": "2024-03-12 14:35", "description": "Rolled back auth-service deployment"},
            {"timestamp": "2024-03-12 14:40", "description": "Errors stopped, monitoring for 15 minutes"},
            {"timestamp": "2024-03-12 14:55", "description": "Incident resolved, postmortem scheduled"}
        ],
        "root_cause": "Auth service v2.3.1 had a memory leak causing OOM crashes",
        "mitigation_steps": [
            "Rolled back auth-service to v2.3.0",
            "Increased health check frequency",
            "Added memory usage alerts"
        ]
    }
}

@router.post("/", response_model=SummaryResponse)
async def generate_summary(request: SummaryRequest):
    """
    Generate incident summary
    
    Supports multiple summary types:
    - status: Quick status update (30 sec read)
    - executive: Executive brief (2 min read)
    - handoff: Technical handoff (5 min read)
    - postmortem: Postmortem draft
    """
    try:
        # Get incident data (in production, fetch from database)
        incident = MOCK_INCIDENTS.get(request.incident_id)
        
        if not incident:
            raise HTTPException(status_code=404, detail="Incident not found")
        
        # Build prompt
        prompt = build_summary_prompt(incident, request.summary_type)
        
        # Generate summary
        response = await llm_client.generate(
            prompt=prompt,
            temperature=0.2,  # Slightly higher for better writing quality
            max_tokens=1000 if request.summary_type == "postmortem" else 500
        )
        
        return SummaryResponse(
            summary=response['text'],
            summary_type=request.summary_type,
            generated_at=datetime.now(),
            incident_id=request.incident_id
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/incidents")
async def list_incidents():
    """List all incidents (for UI dropdown)"""
    return {
        "incidents": [
            {
                "id": incident_id,
                "title": data["title"],
                "severity": data["severity"],
                "status": data["status"]
            }
            for incident_id, data in MOCK_INCIDENTS.items()
        ]
    }

@router.get("/incidents/{incident_id}")
async def get_incident(incident_id: str):
    """Get full incident details"""
    incident = MOCK_INCIDENTS.get(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return {"id": incident_id, **incident}
