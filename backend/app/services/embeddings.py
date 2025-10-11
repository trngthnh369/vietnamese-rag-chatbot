from sentence_transformers import SentenceTransformer
from typing import List, Union
import numpy as np
from functools import lru_cache
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating embeddings using Vietnamese SBERT"""
    
    def __init__(self):
        """Initialize the embedding model"""
        self.model_name = settings.EMBEDDING_MODEL
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the embedding model"""
        try: 
            logger.info(f"Load embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            logger.info(f"Model loaded successfully. Dimension: {self.model.get_sentence_embedding_dimension()}")
        except Exception as e:
            logger.error(f"Error loading embedding model: {e}")
            # Fallback to a smaller model
            logger.info("Falling back to distiluse-base-multilingual-cased-v2")
            self.model = SentenceTransformer('distiluse-base-multilingual-cased-v2')
    
    def encode(self, texts: Union[str, List[str]], 
               normalize: bool = True,
               batch_size: int = 32) -> np.ndarray:
        """
        Encode text(s) into embeddings
        
        Args:
            texts: Single text or list of texts
            normalize: Whether to normalize embeddings
            batch_size: Batch size for encoding
            
        Returns:
            Numpy array of embeddings
        """
        try: 
            if isinstance(texts, str):
                texts = [texts]
            
            embeddings = self.model.encode(
                sentences=texts,
                batch_size=batch_size,
                show_progress_bar=True,
                normalize_embeddings=normalize
            )
            
            return embeddings
        except Exception as e:
            logger.error(f"Error encoding texts: {e}")
            raise
        
    def encode_single(self, text: str, normalize: bool = True) -> np.ndarray:
        """
        Encode a single text into embedding
        
        Args:
            text: Text to encode
            normalize: Whether to normalize embedding
            
        Returns:
            Numpy array of embedding
        """
        return self.encode(text, normalize=normalize)[0]
    
    def similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two embeddings
        
        Args:
            embedding1: First embedding
            embedding2: Second embedding
            
        Returns:
            Similarity score between -1 and 1
        """
        return np.dot(embedding1, embedding2) / (
            np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
        )
        
    def get_dimension(self) -> int:
        """Get embedding dimension"""
        return self.model.get_sentence_embedding_dimension()


@lru_cache()
def get_embedding_service() -> EmbeddingService:
    """Get cached embedding service instance"""
    return EmbeddingService()