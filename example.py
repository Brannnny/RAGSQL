"""Example usage of RAGSQL system."""
from main import RAGSQL


def example_usage():
    """Demonstrate RAGSQL capabilities."""
    print("="*60)
    print("RAGSQL Example Usage")
    print("="*60)
    
    # Initialize system
    print("\n1. Initializing RAGSQL system...")
    ragsql = RAGSQL()
    
    # Index the latest schema
    print("\n2. Indexing schema...")
    ragsql.index_schema()
    
    # Example queries
    queries = [
        "How many customers do we have?",
        "Show me all orders from the last 30 days",
        "What is the total revenue by customer?",
        "List all products with their prices",
        "Show me customers who have placed more than 5 orders"
    ]
    
    print("\n3. Generating SQL queries...")
    print("="*60)
    
    for i, query in enumerate(queries, 1):
        print(f"\nExample {i}:")
        print(f"Query: {query}")
        print("-" * 60)
        
        result = ragsql.generate_sql(query)
        
        print(f"Generated SQL:\n{result['sql']}")
        
        if result['validation']:
            status = "✓ Valid" if result['validation']['valid'] else "✗ Invalid"
            print(f"\nValidation: {status}")
            
            if result['validation']['errors']:
                print("Errors:")
                for error in result['validation']['errors']:
                    print(f"  - {error}")
        
        print("-" * 60)
    
    # Cleanup
    print("\n4. Cleaning up...")
    ragsql.close()
    print("\nDone!")


if __name__ == "__main__":
    example_usage()


