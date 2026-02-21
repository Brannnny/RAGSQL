"""Vector store using PostgreSQL with pgvector."""
import psycopg2
from psycopg2.extras import execute_values
from typing import List, Dict, Any, Optional
import json
from config import settings
from rag.embed import Embedder


class VectorStore:
    """PostgreSQL vector store with pgvector extension."""
    
    def __init__(self):
        """Initialize the vector store connection."""
        self.conn = psycopg2.connect(
            host=settings.postgres_host,
            port=settings.postgres_port,
            database=settings.postgres_db,
            user=settings.postgres_user,
            password=settings.postgres_password
        )
        self.embedder = Embedder()
        self._ensure_extension()
        self._ensure_table()
    
    def _ensure_extension(self):
        """Ensure pgvector extension is installed."""
        with self.conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
            self.conn.commit()
    
    def _ensure_table(self):
        """Ensure the schema_chunks table exists."""
        with self.conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS schema_chunks (
                    id SERIAL PRIMARY KEY,
                    content TEXT NOT NULL,
                    embedding vector(%s) NOT NULL,
                    metadata JSONB,
                    version VARCHAR(50),
                    table_name VARCHAR(255),
                    column_name VARCHAR(255),
                    chunk_type VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """, (settings.vector_dimension,))
            
            # Create indexes for better performance
            cur.execute("""
                CREATE INDEX IF NOT EXISTS schema_chunks_embedding_idx 
                ON schema_chunks USING ivfflat (embedding vector_cosine_ops);
            """)
            
            cur.execute("""
                CREATE INDEX IF NOT EXISTS schema_chunks_version_idx 
                ON schema_chunks (version);
            """)
            
            cur.execute("""
                CREATE INDEX IF NOT EXISTS schema_chunks_table_idx 
                ON schema_chunks (table_name);
            """)
            
            cur.execute("""
                CREATE INDEX IF NOT EXISTS schema_chunks_metadata_idx 
                ON schema_chunks USING GIN (metadata);
            """)
            
            self.conn.commit()
    
    def add_chunks(self, chunks: List[Dict[str, Any]], version: str):
        """Add schema chunks to the vector store.
        
        Args:
            chunks: List of chunk dictionaries with 'content' and 'metadata'
            version: Schema version string
        """
        # Extract content for embedding
        contents = [chunk['content'] for chunk in chunks]
        
        # Generate embeddings
        embeddings = self.embedder.embed_batch(contents)
        
        # Prepare data for insertion
        data = []
        for chunk, embedding in zip(chunks, embeddings):
            data.append((
                chunk['content'],
                json.dumps(embedding),  # Convert to JSON string for vector type
                json.dumps(chunk.get('metadata', {})),
                version,
                chunk.get('metadata', {}).get('table'),
                chunk.get('metadata', {}).get('column'),
                chunk.get('type', 'unknown')
            ))
        
        # Insert into database
        with self.conn.cursor() as cur:
            execute_values(
                cur,
                """
                INSERT INTO schema_chunks 
                (content, embedding, metadata, version, table_name, column_name, chunk_type)
                VALUES %s
                """,
                data,
                template="""
                (%s, %s::vector, %s::jsonb, %s, %s, %s, %s)
                """
            )
            self.conn.commit()
    
    def search(
        self, 
        query_embedding: List[float], 
        top_k: int = 5,
        version: Optional[str] = None,
        table_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Search for similar schema chunks.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            version: Filter by schema version (None for latest)
            table_filter: Filter by table name
            
        Returns:
            List of matching chunks with similarity scores
        """
        embedding_json = json.dumps(query_embedding)
        
        # Build query with optional filters
        query = """
            SELECT 
                content,
                metadata,
                version,
                table_name,
                column_name,
                chunk_type,
                1 - (embedding <=> %s::vector) as similarity
            FROM schema_chunks
            WHERE 1=1
        """
        params = [embedding_json]
        
        if version:
            query += " AND version = %s"
            params.append(version)
        
        if table_filter:
            query += " AND table_name = %s"
            params.append(table_filter)
        
        query += " ORDER BY embedding <=> %s::vector LIMIT %s"
        params.extend([embedding_json, top_k])
        
        with self.conn.cursor() as cur:
            cur.execute(query, params)
            results = cur.fetchall()
        
        return [
            {
                'content': row[0],
                'metadata': row[1],
                'version': row[2],
                'table_name': row[3],
                'column_name': row[4],
                'chunk_type': row[5],
                'similarity': float(row[6])
            }
            for row in results
        ]
    
    def delete_version(self, version: str):
        """Delete all chunks for a specific schema version.
        
        Args:
            version: Schema version to delete
        """
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM schema_chunks WHERE version = %s", (version,))
            self.conn.commit()
    
    def get_version_chunks(self, version: str) -> List[Dict[str, Any]]:
        """Get all chunks for a specific version.
        
        Args:
            version: Schema version
            
        Returns:
            List of chunks
        """
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT content, metadata, table_name, column_name, chunk_type
                FROM schema_chunks
                WHERE version = %s
            """, (version,))
            results = cur.fetchall()
        
        return [
            {
                'content': row[0],
                'metadata': row[1],
                'table_name': row[2],
                'column_name': row[3],
                'chunk_type': row[4]
            }
            for row in results
        ]
    
    def close(self):
        """Close the database connection."""
        self.conn.close()

