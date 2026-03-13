from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime

# Chat models
class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str
    timestamp: Optional[datetime] = None

class ChatRequest(BaseModel):
    query: str
    incident_context: Optional[dict] = None
    conversation_history: List[ChatMessage] = []

class SourceDocument(BaseModel):
    id: str
    content: str
    source_type: Literal["runbook", "incident", "log", "documentation"]
    metadata: dict
    relevance_score: float

class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceDocument]
    confidence: float
    response_id: str
    timestamp: datetime

# Suggestion models
class RootCauseHypothesis(BaseModel):
    hypothesis: str
    probability: Literal["high", "medium", "low"]
    supporting_evidence: List[str]
    diagnostic_steps: List[str]

class ActionSuggestion(BaseModel):
    step: str
    rationale: str
    estimated_time: str
    risk_level: Literal["low", "medium", "high"]

class SuggestionRequest(BaseModel):
    incident_description: str
    affected_service: str
    symptoms: List[str]
    recent_changes: Optional[List[str]] = []

class SuggestionResponse(BaseModel):
    root_causes: List[RootCauseHypothesis]
    immediate_actions: List[ActionSuggestion]
    runbook_links: List[str]
    confidence: float
    timestamp: datetime

# Summary models
class SummaryRequest(BaseModel):
    incident_id: str
    summary_type: Literal["status", "executive", "handoff", "postmortem"]
    additional_context: Optional[dict] = None

class SummaryResponse(BaseModel):
    summary: str
    summary_type: str
    generated_at: datetime
    incident_id: str

# Feedback models
class FeedbackRequest(BaseModel):
    response_id: str
    helpful: bool
    corrections: Optional[str] = None
    selected_sources: Optional[List[str]] = None
    rating: Optional[int] = Field(None, ge=1, le=5)

class FeedbackResponse(BaseModel):
    status: str
    message: str

# Evaluation models
class RetrievalMetrics(BaseModel):
    precision_at_k: float
    recall_at_k: float
    mrr: float  # Mean Reciprocal Rank
    ndcg: float  # Normalized Discounted Cumulative Gain

class AnswerQualityMetrics(BaseModel):
    groundedness_score: float
    hallucination_rate: float
    answer_relevance: float
    source_attribution_accuracy: float

class LatencyMetrics(BaseModel):
    retrieval_latency_ms: float
    llm_latency_ms: float
    total_latency_ms: float
    p50_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float

class EvaluationMetrics(BaseModel):
    retrieval: RetrievalMetrics
    answer_quality: AnswerQualityMetrics
    latency: LatencyMetrics
    total_queries: int
    success_rate: float
    timestamp: datetime

# Incident models
class Incident(BaseModel):
    id: str
    title: str
    description: str
    affected_services: List[str]
    severity: Literal["P0", "P1", "P2", "P3", "P4"]
    status: Literal["investigating", "identified", "monitoring", "resolved"]
    created_at: datetime
    resolved_at: Optional[datetime] = None
    timeline: List[dict]
    root_cause: Optional[str] = None
    mitigation_steps: List[str]
