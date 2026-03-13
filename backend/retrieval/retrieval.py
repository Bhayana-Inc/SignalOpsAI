"""Retrieval pipeline combining embeddings and vector search"""

from typing import List, Dict, Optional
import logging
from retrieval.embeddings import embedding_client
from retrieval.vector_store import vector_store
from config import settings

logger = logging.getLogger(__name__)

class RetrievalPipeline:
    """RAG retrieval pipeline"""
    
    def __init__(self):
        self.embedding_client = embedding_client
        self.vector_store = vector_store
        self.top_k = settings.RETRIEVAL_TOP_K
        self.rerank_top_k = settings.RERANK_TOP_K
    
    async def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        filters: Optional[Dict] = None,
        use_hybrid: bool = True
    ) -> List[Dict]:
        """
        Retrieve relevant documents for a query
        
        Args:
            query: Search query
            top_k: Number of results to return
            filters: Metadata filters (e.g., {"source_type": "runbook"})
            use_hybrid: Whether to use hybrid (semantic + keyword) search
        
        Returns:
            List of relevant documents with scores
        """
        k = top_k or self.top_k
        
        # Generate query embedding
        query_embedding = self.embedding_client.embed_text(query)
        
        # Retrieve documents
        if use_hybrid:
            results = self.vector_store.hybrid_search(
                query_embedding=query_embedding,
                query_text=query,
                top_k=k,
                filters=filters
            )
        else:
            results = self.vector_store.search(
                query_embedding=query_embedding,
                top_k=k,
                filters=filters
            )
        
        logger.info(f"Retrieved {len(results)} documents for query: {query[:50]}...")
        
        return results
    
    async def retrieve_for_incident(
        self,
        incident_description: str,
        affected_service: Optional[str] = None,
        symptoms: Optional[List[str]] = None
    ) -> Dict[str, List[Dict]]:
        """
        Retrieve relevant context for an incident
        
        Returns documents categorized by type
        """
        # Build comprehensive query
        query_parts = [incident_description]
        if symptoms:
            query_parts.extend(symptoms)
        query = " ".join(query_parts)
        
        # Retrieve different types of documents
        results = {
            "runbooks": await self.retrieve(
                query=query,
                filters={"source_type": "runbook"},
                top_k=3
            ),
            "past_incidents": await self.retrieve(
                query=query,
                filters={"source_type": "incident"},
                top_k=3
            ),
            "all": await self.retrieve(
                query=query,
                top_k=self.top_k
            )
        }
        
        return results
    
    def rerank(self, query: str, documents: List[Dict]) -> List[Dict]:
        """
        Rerank documents using cross-encoder or LLM
        For MVP, just return top-k by relevance score
        """
        # Sort by relevance score
        sorted_docs = sorted(
            documents,
            key=lambda x: x.get('relevance_score', 0),
            reverse=True
        )
        
        return sorted_docs[:self.rerank_top_k]

# Global retrieval pipeline
retrieval_pipeline = RetrievalPipeline()
