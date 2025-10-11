import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any, Optional
import logging
from app.config import settings
from app.services import get_embedding_service

logger = logging.getLogger(__name__)


class VectorStore:
    """Vector store service using ChromaDB"""
    
    def __init__(self):
        """Initialize ChromaDB client"""
        self.embedding_service = get_embedding_service()
        # Configure ChromaDB with telemetry disabled
        chroma_settings = ChromaSettings(
            anonymized_telemetry=False,  # Disable telemetry
            allow_reset=True,
            is_persistent=True,
            persist_directory=settings.VECTOR_DB_PATH
        )
        
        # Initialize client
        self.client = chromadb.PersistentClient(
            path=settings.VECTOR_DB_PATH,
            settings=chroma_settings
        )
        self.collection_name = "products"
        self.collection = None
        self._init_collection()

    def _init_collection(self):
        """Initialize or get collection"""
        try:
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            logger.info(f"Collection '{self.collection_name}' initialized. Count: {self.collection.count()}")
        except Exception as e:
            logger.error(f"Error initializing collection: {e}")
            raise
        
    def add_documents(self, 
                     documents: List[str], 
                     metadatas: List[Dict[str, Any]],
                     ids: List[str]) -> None:
        """
        Add documents to the vector store
        
        Args:
            documents: List of document texts
            metadatas: List of metadata dictionaries
            ids: List of unique IDs
        """
        try:
            # Generate embeddings
            embeddings = self.embedding_service.encode(
                texts=documents,
                normalize=True
            )
            
            # Add to collection
            self.collection.add(
                embeddings=embeddings.tolist(),
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )

            logger.info(f"Added {len(documents)} documents to vector store")
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            raise
        
    def add_documents_batch(self,
                           documents: List[str],
                           metadatas: List[Dict[str, Any]],
                           ids: List[str],
                           batch_size: int = 100) -> None:
        """
        Add documents in batches
        
        Args:
            documents: List of document texts
            metadatas: List of metadata dictionaries
            ids: List of unique IDs
            batch_size: Size of each batch
        """
        total = len(documents)
        for i in range(0, total, batch_size):
            end_idx = min(i+batch_size, total)
            batch_docs = documents[i:end_idx]
            batch_metas = metadatas[i:end_idx]
            batch_ids = ids[i:end_idx]
            
            self.add_documents(batch_docs, batch_metas, batch_ids)
            logger.info(f"Processed batch {i//batch_size + 1}/{(total + batch_size - 1)//batch_size}")
    
    def search(self, 
              query: str, 
              n_results: int = 5,
              filter_dict: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Search for similar documents
        
        Args:
            query: Query text
            n_results: Number of results to return
            filter_dict: Optional metadata filter
            
        Returns:
            List of results with documents and metadata
        """
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.encode_single(query, normalize=True)

            # Search
            results = self.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=n_results,
                where=filter_dict
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i in range(len(results['documents'][0])):
                    formatted_results.append({
                        'id': results['ids'][0][i],
                        'document': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results['distances'] else None
                    })
            
            return formatted_results
        except Exception as e:
            logger.error(f"Error searching: {e}")
            return []
        
    def delete_collection(self):
        """Delete the collection"""
        try:
            self.client.delete_collection(self.collection_name)
            logger.info(f"Collection '{self.collection_name}' deleted")
        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
    
    def get_collection_count(self) -> int:
        """Get number of documents in collection"""
        return self.collection.count()

    def update_document(self, doc_id: str, document: str, metadata: Dict[str, Any]) -> None:
        """
        Update a document in the vector store
        
        Args:
            doc_id: Document ID
            document: New document text
            metadata: New metadata
        """
        try:
            embedding = self.embedding_service.encode_single(document, normalize=True)
            
            self.collection.update(
                ids=[doc_id],
                embeddings=[embedding.tolist()],
                documents=[document],
                metadatas=[metadata]
            )
            
            logger.info(f"Updated document: {doc_id}")
        except Exception as e:
            logger.error(f"Error updating document: {e}")
            raise


def get_vector_store() -> VectorStore:
    """Get vector store instance"""
    return VectorStore()
            