"""Vector store implementation for document retrieval"""

import json
import hashlib
from typing import List, Dict, Optional
import numpy as np
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class SimpleVectorStore:
    """
    Simple in-memory vector store for the MVP.
    In production, replace with pgvector, Pinecone, or Weaviate.
    """
    
    def __init__(self):
        self.documents = []
        self.embeddings = []
        self.index_built = False
    
    def add_documents(self, documents: List[Dict], embeddings: List[List[float]]):
        """Add documents with their embeddings to the store"""
        if len(documents) != len(embeddings):
            raise ValueError("Number of documents must match number of embeddings")
        
        for doc, emb in zip(documents, embeddings):
            doc_id = self._generate_id(doc)
            self.documents.append({
                **doc,
                "id": doc_id
            })
            self.embeddings.append(emb)
        
        self.index_built = True
        logger.info(f"Added {len(documents)} documents to vector store")
    
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filters: Optional[Dict] = None
    ) -> List[Dict]:
        """Search for similar documents"""
        if not self.index_built:
            logger.warning("No documents in vector store")
            return []
        
        # Convert to numpy for faster computation
        query_vec = np.array(query_embedding)
        embedding_matrix = np.array(self.embeddings)
        
        # Compute cosine similarity
        similarities = np.dot(embedding_matrix, query_vec) / (
            np.linalg.norm(embedding_matrix, axis=1) * np.linalg.norm(query_vec)
        )
        
        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k * 2]  # Get extra for filtering
        
        # Apply filters if provided
        results = []
        for idx in top_indices:
            doc = self.documents[idx].copy()
            
            # Apply filters
            if filters:
                skip = False
                for key, value in filters.items():
                    if key in doc.get('metadata', {}) and doc['metadata'][key] != value:
                        skip = True
                        break
                if skip:
                    continue
            
            doc['relevance_score'] = float(similarities[idx])
            results.append(doc)
            
            if len(results) >= top_k:
                break
        
        return results
    
    def hybrid_search(
        self,
        query_embedding: List[float],
        query_text: str,
        top_k: int = 5,
        filters: Optional[Dict] = None,
        alpha: float = 0.7  # Weight for semantic search vs keyword
    ) -> List[Dict]:
        """Hybrid search combining semantic and keyword matching"""
        
        # Semantic search
        semantic_results = self.search(query_embedding, top_k=top_k*2, filters=filters)
        
        # Keyword search (simple TF-IDF style)
        query_terms = set(query_text.lower().split())
        keyword_scores = []
        
        for doc in self.documents:
            content = doc.get('content', '').lower()
            score = sum(1 for term in query_terms if term in content) / max(len(query_terms), 1)
            keyword_scores.append((doc['id'], score))
        
        # Combine scores
        combined_scores = {}
        
        # Add semantic scores
        for doc in semantic_results:
            combined_scores[doc['id']] = alpha * doc['relevance_score']
        
        # Add keyword scores
        for doc_id, kw_score in keyword_scores:
            if doc_id in combined_scores:
                combined_scores[doc_id] += (1 - alpha) * kw_score
            else:
                combined_scores[doc_id] = (1 - alpha) * kw_score
        
        # Sort and get top-k
        sorted_ids = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        # Get full documents
        id_to_doc = {doc['id']: doc for doc in self.documents}
        results = []
        for doc_id, score in sorted_ids:
            if doc_id in id_to_doc:
                doc = id_to_doc[doc_id].copy()
                doc['relevance_score'] = float(score)
                results.append(doc)
        
        return results
    
    def save(self, filepath: str):
        """Save vector store to disk"""
        data = {
            'documents': self.documents,
            'embeddings': [emb.tolist() if isinstance(emb, np.ndarray) else emb 
                          for emb in self.embeddings]
        }
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(data, f)
        logger.info(f"Saved vector store to {filepath}")
    
    def load(self, filepath: str):
        """Load vector store from disk"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        self.documents = data['documents']
        self.embeddings = data['embeddings']
        self.index_built = True
        logger.info(f"Loaded {len(self.documents)} documents from {filepath}")
    
    def _generate_id(self, doc: Dict) -> str:
        """Generate unique ID for document"""
        content = doc.get('content', '') + doc.get('source_type', '')
        return hashlib.md5(content.encode()).hexdigest()

# Global vector store instance
vector_store = SimpleVectorStore()
