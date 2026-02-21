"""Retrieval system for schema information."""
from typing import List, Dict, Any, Optional
from rag.embed import Embedder
from rag.store import VectorStore
from schema.manager import SchemaManager
from config import settings


class Retriever:
    """Retrieves relevant schema information for queries."""
    
    def __init__(self, vector_store: Optional[VectorStore] = None, schema_manager: Optional[SchemaManager] = None):
        """Initialize the retriever.
        
        Args:
            vector_store: Vector store instance. If None, creates a new one.
            schema_manager: Schema manager instance. If None, creates a new one.
        """
        self.vector_store = vector_store or VectorStore()
        self.schema_manager = schema_manager or SchemaManager()
        self.embedder = Embedder()
    
    def retrieve(
        self, 
        query: str, 
        top_k: Optional[int] = None,
        version: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant schema chunks for a query.
        
        Args:
            query: User's natural language query
            top_k: Number of chunks to retrieve (defaults to settings.top_k)
            version: Schema version to use (None for latest)
            
        Returns:
            List of relevant schema chunks with metadata
        """
        if top_k is None:
            top_k = settings.top_k
        
        if version is None:
            version = self.schema_manager.get_latest_version()
        
        # Embed the query
        query_embedding = self.embedder.embed(query)
        
        # Search vector store
        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            version=version
        )
        
        return results
    
    def format_context(self, chunks: List[Dict[str, Any]]) -> str:
        """Format retrieved chunks into a context string for the LLM.
        
        Args:
            chunks: List of retrieved schema chunks
            
        Returns:
            Formatted context string
        """
        if not chunks:
            return "No relevant schema information found."
        
        # Group by table for better organization
        tables = {}
        for chunk in chunks:
            table_name = chunk.get('table_name', 'unknown')
            if table_name not in tables:
                tables[table_name] = []
            tables[table_name].append(chunk)
        
        context_parts = ["# Database Schema Information\n"]
        
        for table_name, table_chunks in tables.items():
            context_parts.append(f"## Table: {table_name}\n")
            
            # Deduplicate content
            seen_content = set()
            for chunk in table_chunks:
                content = chunk['content']
                if content not in seen_content:
                    seen_content.add(content)
                    context_parts.append(content)
                    context_parts.append("")  # Empty line between chunks
        
        return "\n".join(context_parts)


