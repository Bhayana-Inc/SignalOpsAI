"""Embeddings module for text vectorization"""

import openai
from typing import List
from config import settings
import logging
import numpy as np

logger = logging.getLogger(__name__)

class EmbeddingClient:
    """Client for generating text embeddings"""
    
    def __init__(self):
        if not settings.OPENAI_API_KEY:
            logger.warning("OPENAI_API_KEY not set, using mock embeddings")
            self.use_mock = True
        else:
            self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            self.use_mock = False
        
        self.model = settings.EMBEDDING_MODEL
        self.dimension = settings.EMBEDDING_DIMENSION
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        return self.embed_texts([text])[0]
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        if self.use_mock:
            return self._mock_embeddings(texts)
        
        try:
            response = self.client.embeddings.create(
                input=texts,
                model=self.model
            )
            return [item.embedding for item in response.data]
        
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            logger.warning("Falling back to mock embeddings")
            return self._mock_embeddings(texts)
    
    def _mock_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate mock embeddings based on text hash (for testing without API key)"""
        embeddings = []
        for text in texts:
            # Use hash to generate deterministic "embedding"
            np.random.seed(hash(text) % (2**32))
            embedding = np.random.randn(self.dimension).tolist()
            # Normalize
            norm = np.linalg.norm(embedding)
            embedding = (np.array(embedding) / norm).tolist()
            embeddings.append(embedding)
        
        return embeddings

# Global embedding client
embedding_client = EmbeddingClient()
