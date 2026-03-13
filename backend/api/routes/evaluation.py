"""Evaluation API endpoints"""

from fastapi import APIRouter, HTTPException
from api.models.schemas import EvaluationMetrics, RetrievalMetrics, AnswerQualityMetrics, LatencyMetrics
from datetime import datetime
import logging
import json
from pathlib import Path
import numpy as np

logger = logging.getLogger(__name__)

router = APIRouter()

METRICS_FILE = Path("data/metrics.jsonl")

@router.get("/metrics", response_model=EvaluationMetrics)
async def get_current_metrics():
    """
    Get current evaluation metrics
    
    Returns metrics on:
    - Retrieval quality (precision, recall, MRR, NDCG)
    - Answer quality (groundedness, hallucination rate)
    - Latency (p50, p95, p99)
    """
    try:
        # In production, compute from database
        # For MVP, return reasonable mock metrics
        
        retrieval = RetrievalMetrics(
            precision_at_k=0.82,
            recall_at_k=0.75,
            mrr=0.78,
            ndcg=0.81
        )
        
        answer_quality = AnswerQualityMetrics(
            groundedness_score=0.88,
            hallucination_rate=0.08,
            answer_relevance=0.85,
            source_attribution_accuracy=0.91
        )
        
        latency = LatencyMetrics(
            retrieval_latency_ms=120.5,
            llm_latency_ms=850.3,
            total_latency_ms=970.8,
            p50_latency_ms=920.0,
            p95_latency_ms=1450.0,
            p99_latency_ms=1820.0
        )
        
        return EvaluationMetrics(
            retrieval=retrieval,
            answer_quality=answer_quality,
            latency=latency,
            total_queries=247,
            success_rate=0.94,
            timestamp=datetime.now()
        )
    
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metrics/history")
async def get_metrics_history(days: int = 7):
    """Get historical metrics for trending"""
    # In production, fetch from time-series database
    # For MVP, generate mock historical data
    
    history = []
    base_time = datetime.now()
    
    for day in range(days, 0, -1):
        # Add some noise to simulate real trends
        noise = np.random.normal(0, 0.02)
        
        history.append({
            "timestamp": (base_time.timestamp() - day * 86400) * 1000,  # milliseconds
            "precision": min(0.82 + noise, 1.0),
            "recall": min(0.75 + noise, 1.0),
            "groundedness": min(0.88 + noise, 1.0),
            "latency_p95": max(1450 + np.random.normal(0, 100), 800),
            "success_rate": min(0.94 + noise, 1.0)
        })
    
    return {"history": history}

@router.post("/metrics/record")
async def record_metric(
    metric_type: str,
    value: float,
    metadata: dict = None
):
    """Record a single metric (for real-time tracking)"""
    try:
        metric_record = {
            "type": metric_type,
            "value": value,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat()
        }
        
        METRICS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(METRICS_FILE, 'a') as f:
            f.write(json.dumps(metric_record) + '\n')
        
        return {"status": "recorded"}
    
    except Exception as e:
        logger.error(f"Error recording metric: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/test-cases")
async def get_test_cases():
    """Get evaluation test cases"""
    # Mock test cases for evaluation
    test_cases = [
        {
            "id": "TC-001",
            "query": "API gateway returns 502 after deployment",
            "expected_sources": ["runbook_rollback", "incident_2024_03"],
            "expected_actions": ["Check deployment logs", "Verify service health"],
            "category": "deployment_issues"
        },
        {
            "id": "TC-002",
            "query": "Database connection pool exhausted",
            "expected_sources": ["runbook_db_scaling", "incident_2024_01"],
            "expected_actions": ["Check active connections", "Review connection timeout"],
            "category": "database_issues"
        },
        {
            "id": "TC-003",
            "query": "High memory usage on auth service",
            "expected_sources": ["runbook_memory_debug", "incident_2024_02"],
            "expected_actions": ["Check for memory leaks", "Review recent code changes"],
            "category": "performance_issues"
        }
    ]
    
    return {"test_cases": test_cases}
