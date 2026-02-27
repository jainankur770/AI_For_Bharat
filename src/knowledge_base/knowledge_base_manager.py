"""
Knowledge Base Manager for India-specific agricultural data
"""
from typing import List, Optional, Dict, Any
from src.models.data_models import QueryType, RetrievalResult
from src.aws.bedrock_client import BedrockClient
from src.knowledge_base.chromadb_manager import ChromaDBManager
from src.utils.logging_utils import get_lambda_logger


class KnowledgeBaseManager:
    """Manages access to India-specific agricultural knowledge bases"""
    
    def __init__(self, s3_bucket: str, bedrock_client: BedrockClient,
                 chromadb_manager: ChromaDBManager):
        """
        Initialize Knowledge Base Manager
        
        Args:
            s3_bucket: S3 bucket for data storage
            bedrock_client: Bedrock client for embeddings
            chromadb_manager: ChromaDB manager for vector search
        """
        self.s3_bucket = s3_bucket
        self.bedrock_client = bedrock_client
        self.chromadb_manager = chromadb_manager
        self.logger = get_lambda_logger(__name__)
        
        # Collection mapping
        self.collection_map = {
            QueryType.SOIL: "soil_knowledge",
            QueryType.WEATHER: "weather_knowledge",
            QueryType.YIELD: "yield_knowledge",
            QueryType.PRICE: "price_knowledge"
        }
    
    def retrieve_knowledge(self, query: str, query_type: QueryType,
                          location: str, crop_type: Optional[str] = None,
                          top_k: int = 5) -> RetrievalResult:
        """
        Retrieve relevant knowledge from India-specific knowledge bases
        
        Args:
            query: Query string describing information need
            query_type: Type of query (SOIL, WEATHER, YIELD, PRICE)
            location: Indian state/district (e.g., "Maharashtra, Pune")
            crop_type: Optional crop name for filtering
            top_k: Number of results to return
            
        Returns:
            RetrievalResult with documents, relevance scores, and citations
        """
        try:
            self.logger.info(
                f"Retrieving {query_type.value} knowledge for {location}, crop: {crop_type}"
            )
            
            # Generate query embedding
            query_embeddings = self.bedrock_client.generate_embeddings([query])
            query_embedding = query_embeddings[0]
            
            # Build metadata filter
            metadata_filter = self._build_metadata_filter(location, crop_type)
            
            # Get collection name
            collection_name = self.collection_map[query_type]
            
            # Perform similarity search
            result = self.chromadb_manager.similarity_search(
                collection_name=collection_name,
                query_embedding=query_embedding,
                n_results=top_k,
                metadata_filter=metadata_filter
            )
            
            # Filter results by relevance threshold
            filtered_result = self._filter_by_relevance(result, threshold=0.7)
            
            self.logger.info(
                f"Retrieved {len(filtered_result.documents)} relevant documents "
                f"(filtered from {len(result.documents)})"
            )
            
            return filtered_result
            
        except Exception as e:
            self.logger.error(f"Error retrieving knowledge: {str(e)}")
            # Return empty result instead of failing
            return RetrievalResult(
                documents=[],
                relevance_scores=[],
                source_citations=[]
            )
    
    def _build_metadata_filter(self, location: str, 
                               crop_type: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Build metadata filter for ChromaDB query
        
        Args:
            location: Location string (e.g., "Maharashtra, Pune")
            crop_type: Optional crop type
            
        Returns:
            Metadata filter dictionary or None
        """
        filters = {}
        
        # Parse location
        location_parts = [part.strip() for part in location.split(',')]
        if len(location_parts) >= 2:
            state = location_parts[-1]
            district = location_parts[-2]
            
            # Add state filter (exact match or contains)
            filters["state"] = state
        
        # Add crop filter if provided
        if crop_type:
            filters["crop"] = crop_type
        
        return filters if filters else None
    
    def _filter_by_relevance(self, result: RetrievalResult, 
                            threshold: float = 0.7) -> RetrievalResult:
        """
        Filter results by relevance threshold
        
        Args:
            result: Original retrieval result
            threshold: Minimum relevance score (0-1)
            
        Returns:
            Filtered retrieval result
        """
        filtered_docs = []
        filtered_scores = []
        filtered_citations = []
        
        for doc, score, citation in zip(result.documents, result.relevance_scores, 
                                       result.source_citations):
            if score >= threshold:
                filtered_docs.append(doc)
                filtered_scores.append(score)
                filtered_citations.append(citation)
        
        return RetrievalResult(
            documents=filtered_docs,
            relevance_scores=filtered_scores,
            source_citations=filtered_citations
        )
    
    def assemble_context(self, retrieval_result: RetrievalResult, 
                        max_tokens: int = 10000) -> str:
        """
        Assemble retrieved documents into context for Claude
        
        Args:
            retrieval_result: Result from knowledge retrieval
            max_tokens: Maximum tokens for context (approximate)
            
        Returns:
            Formatted context string
        """
        if not retrieval_result.documents:
            return "No relevant knowledge found in the database."
        
        context_parts = []
        total_chars = 0
        max_chars = max_tokens * 4  # Rough estimate: 1 token ≈ 4 characters
        
        for i, (doc, score, citation) in enumerate(zip(
            retrieval_result.documents,
            retrieval_result.relevance_scores,
            retrieval_result.source_citations
        ), 1):
            # Format document with citation
            doc_text = f"[Document {i}] (Source: {citation}, Relevance: {score:.2f})\n{doc}\n"
            
            # Check if adding this document would exceed limit
            if total_chars + len(doc_text) > max_chars:
                self.logger.warning(
                    f"Context limit reached. Including {i-1} of {len(retrieval_result.documents)} documents."
                )
                break
            
            context_parts.append(doc_text)
            total_chars += len(doc_text)
        
        context = "\n---\n".join(context_parts)
        
        self.logger.info(
            f"Assembled context with {len(context_parts)} documents, "
            f"~{total_chars} characters (~{total_chars // 4} tokens)"
        )
        
        return context
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings using AWS Bedrock Titan Embeddings
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            List of embedding vectors (1536 dimensions each)
        """
        return self.bedrock_client.generate_embeddings(texts)
