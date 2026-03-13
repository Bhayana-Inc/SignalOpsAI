"""Suggestions API endpoints"""

from fastapi import APIRouter, HTTPException
from api.models.schemas import (
    SuggestionRequest, 
    SuggestionResponse,
    RootCauseHypothesis,
    ActionSuggestion
)
from agents.llm_client import llm_client
from agents.prompts import SUGGESTION_SYSTEM_PROMPT, build_suggestion_prompt
from retrieval.retrieval import retrieval_pipeline
from datetime import datetime
import logging
import json

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/", response_model=SuggestionResponse)
async def get_suggestions(request: SuggestionRequest):
    """
    Generate diagnostic suggestions for an incident
    
    Returns structured root cause hypotheses and immediate action recommendations
    """
    try:
        # Retrieve relevant context
        context = await retrieval_pipeline.retrieve_for_incident(
            incident_description=request.incident_description,
            affected_service=request.affected_service,
            symptoms=request.symptoms
        )
        
        # Build prompt
        incident_data = {
            'affected_service': request.affected_service,
            'symptoms': request.symptoms,
            'recent_changes': request.recent_changes or []
        }
        
        prompt = build_suggestion_prompt(incident_data, context['all'])
        
        # Generate structured response
        response = await llm_client.generate(
            prompt=prompt,
            system_prompt=SUGGESTION_SYSTEM_PROMPT,
            temperature=0.1,
            json_mode=True
        )
        
        # Parse JSON response
        if isinstance(response['text'], str):
            suggestion_data = json.loads(response['text'])
        else:
            suggestion_data = response['text']
        
        # Extract runbook links from context
        runbook_links = [
            doc.get('metadata', {}).get('source_path', f"runbook_{doc['id'][:8]}")
            for doc in context['runbooks']
        ]
        
        # Build response
        root_causes = [
            RootCauseHypothesis(**rc)
            for rc in suggestion_data.get('root_causes', [])
        ]
        
        immediate_actions = [
            ActionSuggestion(**action)
            for action in suggestion_data.get('immediate_actions', [])
        ]
        
        return SuggestionResponse(
            root_causes=root_causes,
            immediate_actions=immediate_actions,
            runbook_links=runbook_links,
            confidence=suggestion_data.get('confidence', 0.7),
            timestamp=datetime.now()
        )
    
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON response: {e}")
        raise HTTPException(status_code=500, detail="Failed to parse LLM response as JSON")
    
    except Exception as e:
        logger.error(f"Error in suggestions endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/validate")
async def validate_suggestion(suggestion_id: str, validated: bool):
    """Record whether a suggestion was helpful (for feedback loop)"""
    # In production, store in database for model improvement
    return {
        "suggestion_id": suggestion_id,
        "validated": validated,
        "status": "recorded"
    }
