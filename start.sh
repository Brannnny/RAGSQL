#!/bin/bash
# Simple script to start RAGSQL without docker-compose

set -e

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
else
    echo "Error: .env file not found. Please create it from .env.docker.example"
    exit 1
fi

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Starting RAGSQL...${NC}"

# Start PostgreSQL if not running
if ! docker ps | grep -q ragsql-postgres; then
    echo -e "${BLUE}Starting PostgreSQL...${NC}"
    docker run -d \
        --name ragsql-postgres \
        -e POSTGRES_PASSWORD="${POSTGRES_PASSWORD}" \
        -e POSTGRES_DB="${POSTGRES_DB:-ragsql}" \
        -e POSTGRES_USER="${POSTGRES_USER:-postgres}" \
        -p "${POSTGRES_PORT:-5432}:5432" \
        pgvector/pgvector:pg14
    
    echo -e "${GREEN}PostgreSQL started!${NC}"
    echo "Waiting for PostgreSQL to be ready..."
    sleep 5
else
    echo -e "${GREEN}PostgreSQL already running${NC}"
fi

# Build RAGSQL image if needed
if ! docker images | grep -q ragsql; then
    echo -e "${BLUE}Building RAGSQL image...${NC}"
    docker build -t ragsql .
fi

# Run command
echo -e "${BLUE}Running: $@${NC}"
docker run --rm \
    --link ragsql-postgres:postgres \
    -v "$(pwd)/schemas:/app/schemas:ro" \
    -e POSTGRES_HOST=postgres \
    -e POSTGRES_PASSWORD="${POSTGRES_PASSWORD}" \
    -e POSTGRES_DB="${POSTGRES_DB:-ragsql}" \
    -e POSTGRES_USER="${POSTGRES_USER:-postgres}" \
    -e POSTGRES_PORT="${POSTGRES_PORT:-5432}" \
    -e OPENAI_API_KEY="${OPENAI_API_KEY}" \
    -e OPENAI_MODEL="${OPENAI_MODEL:-gpt-4o-mini}" \
    -e EMBEDDING_MODEL="${EMBEDDING_MODEL:-text-embedding-3-small}" \
    -e SCHEMA_DIR=/app/schemas \
    -e TOP_K="${TOP_K:-5}" \
    ragsql "$@"

