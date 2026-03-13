"""Chat API endpoints"""

from fastapi import APIRouter, HTTPException
from api.models.schemas import ChatRequest, ChatResponse, SourceDocument
from agents.llm_client import llm_client
from agents.prompts import INCIDENT_CHAT_SYSTEM_PROMPT, build_chat_prompt
from retrieval.retrieval import retrieval_pipeline
from datetime import datetime
import uuid
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Context-aware incident chat endpoint
    
    Retrieves relevant runbooks and past incidents, then generates
    a helpful response with source attribution.
    """
    try:
        # Retrieve relevant context
        filters = None
        if request.incident_context and 'affected_service' in request.incident_context:
            filters = {"service": request.incident_context['affected_service']}
        
        context_docs = await retrieval_pipeline.retrieve(
            query=request.query,
            filters=filters,
            top_k=5
        )
        
        # Build prompt with context
        prompt = build_chat_prompt(request.query, context_docs)
        
        # Generate response
        response = await llm_client.generate(
            prompt=prompt,
            system_prompt=INCIDENT_CHAT_SYSTEM_PROMPT,
            temperature=0.1
        )
        
        # Calculate confidence based on retrieval scores
        avg_score = sum(doc.get('relevance_score', 0) for doc in context_docs) / max(len(context_docs), 1)
        confidence = min(avg_score * 1.2, 1.0)  # Scale up slightly, cap at 1.0
        
        # Format sources
        sources = [
            SourceDocument(
                id=doc['id'],
                content=doc['content'][:500] + "..." if len(doc['content']) > 500 else doc['content'],
                source_type=doc['source_type'],
                metadata=doc.get('metadata', {}),
                relevance_score=doc.get('relevance_score', 0.0)
            )
            for doc in context_docs
        ]
        
        return ChatResponse(
            answer=response['text'],
            sources=sources,
            confidence=confidence,
            response_id=str(uuid.uuid4()),
            timestamp=datetime.now()
        )
    
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history/{conversation_id}")
async def get_chat_history(conversation_id: str):
    """Get chat history for a conversation (stub for MVP)"""
    # In production, fetch from database
    return {
        "conversation_id": conversation_id,
        "messages": [],
        "status": "not_implemented"
    }
