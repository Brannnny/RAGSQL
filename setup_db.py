"""Setup script for PostgreSQL database and pgvector extension."""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from config import settings


def setup_database():
    """Create database and enable pgvector extension."""
    # Connect to postgres database to create our database
    conn = psycopg2.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        database="postgres",  # Connect to default postgres DB
        user=settings.postgres_user,
        password=settings.postgres_password
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    
    cur = conn.cursor()
    
    # Create database if it doesn't exist
    try:
        cur.execute(f"CREATE DATABASE {settings.postgres_db};")
        print(f"Database '{settings.postgres_db}' created successfully")
    except psycopg2.errors.DuplicateDatabase:
        print(f"Database '{settings.postgres_db}' already exists")
    
    cur.close()
    conn.close()
    
    # Now connect to our database and enable pgvector
    conn = psycopg2.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        database=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    
    cur = conn.cursor()
    
    # Enable pgvector extension
    try:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        print("pgvector extension enabled")
    except Exception as e:
        print(f"Error enabling pgvector: {e}")
        print("Make sure pgvector is installed in your PostgreSQL instance")
    
    cur.close()
    conn.close()
    
    print("Database setup complete!")


if __name__ == "__main__":
    setup_database()


