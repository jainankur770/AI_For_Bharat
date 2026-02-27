"""
ChromaDB vector store manager for Lambda deployment
"""
import os
import json
import tempfile
import shutil
from typing import List, Dict, Any, Optional
import boto3
import chromadb
from chromadb.config import Settings

from src.models.data_models import QueryType, RetrievalResult
from src.utils.logging_utils import get_lambda_logger


class ChromaDBManager:
    """Manages ChromaDB vector store with S3 persistence"""
    
    def __init__(self, s3_bucket: str, s3_prefix: str = "chromadb"):
        """
        Initialize ChromaDB manager
        
        Args:
            s3_bucket: S3 bucket for persistence
            s3_prefix: S3 key prefix for ChromaDB data
        """
        self.s3_bucket = s3_bucket
        self.s3_prefix = s3_prefix
        self.s3_client = boto3.client('s3')
        self.logger = get_lambda_logger(__name__)
        
        # Create temporary directory for ChromaDB
        self.temp_dir = tempfile.mkdtemp()
        self.chroma_path = os.path.join(self.temp_dir, "chroma_db")
        
        # Initialize ChromaDB client
        self.client = None
        self.collections = {}
    
    def load_from_s3(self):
        """Load ChromaDB snapshot from S3 on Lambda cold start"""
        try:
            self.logger.info(f"Loading ChromaDB from S3: {self.s3_bucket}/{self.s3_prefix}")
            
            # List all objects in the ChromaDB prefix
            response = self.s3_client.list_objects_v2(
                Bucket=self.s3_bucket,
                Prefix=self.s3_prefix
            )
            
            if 'Contents' not in response:
                self.logger.warning("No ChromaDB data found in S3. Initializing empty database.")
                self._initialize_empty_db()
                return
            
            # Download all files
            os.makedirs(self.chroma_path, exist_ok=True)
            
            for obj in response['Contents']:
                key = obj['Key']
                # Remove prefix to get relative path
                relative_path = key[len(self.s3_prefix):].lstrip('/')
                if not relative_path:
                    continue
                
                local_path = os.path.join(self.chroma_path, relative_path)
                os.makedirs(os.path.dirname(local_path), exist_ok=True)
                
                self.logger.debug(f"Downloading {key} to {local_path}")
                self.s3_client.download_file(self.s3_bucket, key, local_path)
            
            # Initialize ChromaDB client
            self.client = chromadb.PersistentClient(
                path=self.chroma_path,
                settings=Settings(anonymized_telemetry=False)
            )
            
            # Load collections
            self._load_collections()
            
            self.logger.info("ChromaDB loaded successfully from S3")
            
        except Exception as e:
            self.logger.error(f"Error loading ChromaDB from S3: {str(e)}")
            self.logger.warning("Initializing empty database")
            self._initialize_empty_db()
    
    def save_to_s3(self):
        """Save ChromaDB snapshot to S3 after updates"""
        try:
            self.logger.info(f"Saving ChromaDB to S3: {self.s3_bucket}/{self.s3_prefix}")
            
            # Walk through ChromaDB directory and upload all files
            for root, dirs, files in os.walk(self.chroma_path):
                for file in files:
                    local_path = os.path.join(root, file)
                    # Get relative path from chroma_path
                    relative_path = os.path.relpath(local_path, self.chroma_path)
                    s3_key = f"{self.s3_prefix}/{relative_path}"
                    
                    self.logger.debug(f"Uploading {local_path} to {s3_key}")
                    self.s3_client.upload_file(local_path, self.s3_bucket, s3_key)
            
            self.logger.info("ChromaDB saved successfully to S3")
            
        except Exception as e:
            self.logger.error(f"Error saving ChromaDB to S3: {str(e)}")
            raise
    
    def _initialize_empty_db(self):
        """Initialize empty ChromaDB"""
        os.makedirs(self.chroma_path, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=self.chroma_path,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Create collections for each data type
        collection_names = ["soil_knowledge", "weather_knowledge", 
                          "yield_knowledge", "price_knowledge"]
        
        for name in collection_names:
            self.collections[name] = self.client.get_or_create_collection(
                name=name,
                metadata={"description": f"Knowledge base for {name.split('_')[0]} data"}
            )
        
        self.logger.info("Initialized empty ChromaDB with collections")
    
    def _load_collections(self):
        """Load existing collections"""
        try:
            collection_names = ["soil_knowledge", "weather_knowledge",
                              "yield_knowledge", "price_knowledge"]
            
            for name in collection_names:
                self.collections[name] = self.client.get_or_create_collection(name=name)
            
            self.logger.info(f"Loaded {len(self.collections)} collections")
            
        except Exception as e:
            self.logger.error(f"Error loading collections: {str(e)}")
            raise
    
    def add_documents(self, collection_name: str, documents: List[str],
                     embeddings: List[List[float]], metadatas: List[Dict[str, Any]],
                     ids: List[str]):
        """
        Add documents to a collection
        
        Args:
            collection_name: Name of the collection
            documents: List of document texts
            embeddings: List of embedding vectors
            metadatas: List of metadata dictionaries
            ids: List of document IDs
        """
        try:
            if collection_name not in self.collections:
                raise ValueError(f"Collection {collection_name} not found")
            
            collection = self.collections[collection_name]
            
            collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            
            self.logger.info(f"Added {len(documents)} documents to {collection_name}")
            
        except Exception as e:
            self.logger.error(f"Error adding documents to {collection_name}: {str(e)}")
            raise
    
    def similarity_search(self, collection_name: str, query_embedding: List[float],
                         n_results: int = 5, 
                         metadata_filter: Optional[Dict[str, Any]] = None) -> RetrievalResult:
        """
        Perform similarity search in a collection
        
        Args:
            collection_name: Name of the collection
            query_embedding: Query embedding vector
            n_results: Number of results to return
            metadata_filter: Optional metadata filter
            
        Returns:
            RetrievalResult with documents, scores, and citations
        """
        try:
            if collection_name not in self.collections:
                raise ValueError(f"Collection {collection_name} not found")
            
            collection = self.collections[collection_name]
            
            # Perform query
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=metadata_filter
            )
            
            # Extract results
            documents = results['documents'][0] if results['documents'] else []
            distances = results['distances'][0] if results['distances'] else []
            metadatas = results['metadatas'][0] if results['metadatas'] else []
            
            # Convert distances to similarity scores (1 - distance for cosine)
            # ChromaDB uses L2 distance by default, so we convert
            relevance_scores = [1.0 / (1.0 + dist) for dist in distances]
            
            # Extract source citations from metadata
            source_citations = [
                meta.get('source', 'Unknown source') for meta in metadatas
            ]
            
            self.logger.info(
                f"Similarity search in {collection_name} returned {len(documents)} results"
            )
            
            return RetrievalResult(
                documents=documents,
                relevance_scores=relevance_scores,
                source_citations=source_citations
            )
            
        except Exception as e:
            self.logger.error(f"Error in similarity search: {str(e)}")
            raise
    
    def get_collection_stats(self, collection_name: str) -> Dict[str, Any]:
        """
        Get statistics for a collection
        
        Args:
            collection_name: Name of the collection
            
        Returns:
            Dictionary with collection statistics
        """
        try:
            if collection_name not in self.collections:
                raise ValueError(f"Collection {collection_name} not found")
            
            collection = self.collections[collection_name]
            count = collection.count()
            
            return {
                "name": collection_name,
                "document_count": count,
                "metadata": collection.metadata
            }
            
        except Exception as e:
            self.logger.error(f"Error getting collection stats: {str(e)}")
            raise
    
    def cleanup(self):
        """Clean up temporary directory"""
        try:
            if os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
                self.logger.info("Cleaned up temporary ChromaDB directory")
        except Exception as e:
            self.logger.warning(f"Error cleaning up temp directory: {str(e)}")
