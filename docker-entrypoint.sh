#!/bin/bash
# Docker entrypoint script for RAGSQL
# Handles database initialization and optional schema indexing

set -e

echo "RAGSQL Docker Entrypoint"
echo "========================="

# Wait for PostgreSQL to be ready
echo "Waiting for PostgreSQL to be ready..."
until python -c "import psycopg2; psycopg2.connect(
    host='${POSTGRES_HOST}',
    port=${POSTGRES_PORT},
    database='${POSTGRES_DB}',
    user='${POSTGRES_USER}',
    password='${POSTGRES_PASSWORD}'
)" 2>/dev/null; do
    echo "PostgreSQL is unavailable - sleeping"
    sleep 1
done

echo "PostgreSQL is ready!"

# Check if database needs initialization
echo "Checking if database needs initialization..."
python -c "
import psycopg2
from config import settings

try:
    conn = psycopg2.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        database=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password
    )
    cur = conn.cursor()
    cur.execute(\"SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname = 'vector');\")
    has_vector = cur.fetchone()[0]
    cur.close()
    conn.close()
    
    if not has_vector:
        print('pgvector extension not found - database needs initialization')
        exit(1)
    else:
        print('Database is already initialized')
        exit(0)
except Exception as e:
    print(f'Error checking database: {e}')
    exit(1)
" || {
    echo "Initializing database..."
    python setup_db.py
    echo "Database initialized successfully!"
}

# Check if AUTO_INDEX environment variable is set
if [ "${AUTO_INDEX:-false}" = "true" ]; then
    echo "Auto-indexing schemas..."
    python main.py --index
    echo "Schema indexing complete!"
fi

# Execute the main command
echo "Starting RAGSQL..."
exec "$@"

