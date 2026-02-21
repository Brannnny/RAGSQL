"""Main orchestration pipeline for RAGSQL."""
from typing import Optional, Dict, Any
from rag.retrieve import Retriever
from rag.generate import SQLGenerator
from rag.validate import SQLValidator
from rag.store import VectorStore
from schema.manager import SchemaManager
from config import settings
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class RAGSQL:
    """Main RAGSQL system for SQL query generation."""
    
    def __init__(self):
        """Initialize the RAGSQL system."""
        self.schema_manager = SchemaManager(settings.schema_dir)
        self.vector_store = VectorStore()
        self.retriever = Retriever(self.vector_store, self.schema_manager)
        self.generator = SQLGenerator()
        self.validator = SQLValidator(self.schema_manager)
        logger.info("RAGSQL system initialized")
    
    def index_schema(self, version: Optional[str] = None):
        """Index a schema version into the vector store.
        
        Args:
            version: Schema version to index. If None, indexes the latest.
        """
        if version is None:
            version = self.schema_manager.get_latest_version()
        
        logger.info(f"Indexing schema version {version}")
        
        # Load schema
        schema = self.schema_manager.get_schema(version)
        
        # Convert to chunks
        chunks = schema.to_text_chunks()
        
        # Delete existing chunks for this version
        self.vector_store.delete_version(version)
        
        # Add new chunks
        self.vector_store.add_chunks(chunks, version)
        
        logger.info(f"Indexed {len(chunks)} chunks for version {version}")
    
    def generate_sql(
        self,
        query: str,
        version: Optional[str] = None,
        top_k: Optional[int] = None,
        validate: bool = True
    ) -> Dict[str, Any]:
        """Generate SQL query from natural language.
        
        Args:
            query: User's natural language query
            version: Schema version to use (None for latest)
            top_k: Number of schema chunks to retrieve
            validate: Whether to validate the generated SQL
            
        Returns:
            Dictionary with 'sql', 'context', 'validation', and 'metadata'
        """
        logger.info(f"Generating SQL for query: {query}")
        
        # Retrieve relevant schema information
        chunks = self.retriever.retrieve(query, top_k=top_k, version=version)
        context = self.retriever.format_context(chunks)
        
        logger.info(f"Retrieved {len(chunks)} relevant schema chunks")
        
        # Generate SQL
        generation_result = self.generator.generate(query, context)
        sql = generation_result['sql']
        
        logger.info(f"Generated SQL: {sql[:100]}...")
        
        # Validate SQL
        validation_result = None
        if validate:
            validation_result = self.validator.validate(sql, version=version)
            if not validation_result['valid']:
                logger.warning(f"SQL validation failed: {validation_result['errors']}")
        
        return {
            'sql': sql,
            'context': context,
            'validation': validation_result,
            'metadata': {
                'version': version or self.schema_manager.get_latest_version(),
                'chunks_retrieved': len(chunks),
                'generation': generation_result
            }
        }
    
    def close(self):
        """Close connections and cleanup."""
        self.vector_store.close()
        logger.info("RAGSQL system closed")


def main():
    """Example usage of RAGSQL."""
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='RAGSQL: Generate SQL from natural language')
    parser.add_argument('query', nargs='*', help='Natural language query')
    parser.add_argument('--index', action='store_true', help='Index the latest schema')
    parser.add_argument('--version', type=str, help='Schema version to use')
    parser.add_argument('--top-k', type=int, help='Number of schema chunks to retrieve')
    
    args = parser.parse_args()
    
    # Initialize system
    ragsql = RAGSQL()
    
    try:
        # Index schema if requested
        if args.index:
            print("Indexing schema...")
            ragsql.index_schema(version=args.version)
            print("Schema indexed successfully!")
            return
        
        # Get query
        if args.query:
            query = " ".join(args.query)
        else:
            query = "How many customers do we have?"
            print("No query provided, using example query...")
        
        print(f"\nQuery: {query}")
        print("\nGenerating SQL...")
        
        result = ragsql.generate_sql(
            query, 
            version=args.version,
            top_k=args.top_k
        )
        
        print(f"\n{'='*60}")
        print("Generated SQL:")
        print(f"{'='*60}")
        print(result['sql'])
        print(f"{'='*60}")
        
        if result['validation']:
            if result['validation']['valid']:
                print("\n✓ SQL validation passed")
            else:
                print(f"\n✗ SQL validation failed:")
                for error in result['validation']['errors']:
                    print(f"  - {error}")
            
            if result['validation']['warnings']:
                print("\nWarnings:")
                for warning in result['validation']['warnings']:
                    print(f"  - {warning}")
            
            if result['validation']['info']:
                print("\nInfo:")
                for info in result['validation']['info']:
                    print(f"  - {info}")
        
        print(f"\nSchema version: {result['metadata']['version']}")
        print(f"Chunks retrieved: {result['metadata']['chunks_retrieved']}")
    
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        print(f"\nError: {e}")
        sys.exit(1)
    
    finally:
        # Cleanup
        ragsql.close()


if __name__ == "__main__":
    main()

