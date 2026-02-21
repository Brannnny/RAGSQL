# Docker Deployment Guide for RAGSQL

This guide explains how to deploy RAGSQL using Docker and Docker Compose.

## Prerequisites

- Docker (version 20.10+)
- Docker Compose (version 2.0+)
- OpenAI API key

## Quick Start

### 1. Prepare Environment Variables

Create or update your `.env` file in the project root:

```bash
# OpenAI Configuration (REQUIRED)
OPENAI_API_KEY=your_openai_api_key_here

# PostgreSQL Configuration (REQUIRED)
POSTGRES_PASSWORD=your_secure_password_here

# Optional: Override defaults
POSTGRES_DB=ragsql
POSTGRES_USER=postgres
POSTGRES_PORT=5432
OPENAI_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
TOP_K=5
```

### 2. Build and Start Services

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Check service status
docker-compose ps
```

### 3. Initialize Database and Index Schemas

```bash
# Initialize the database (creates database and enables pgvector)
docker-compose exec ragsql python setup_db.py

# Index your schemas
docker-compose exec ragsql python main.py --index
```

### 4. Use RAGSQL

**Command Line:**
```bash
# Generate SQL from natural language
docker-compose exec ragsql python main.py "How many customers do we have?"

# With specific schema version
docker-compose exec ragsql python main.py --version 1.0.0 "Show me all orders"
```

**Python API:**
```bash
# Start API server
docker-compose exec ragsql python api_server.py

# Or run in background
docker-compose exec -d ragsql python api_server.py
```

Then access the API at `http://localhost:8000`

## Docker Compose Services

### PostgreSQL Service

- **Image**: `pgvector/pgvector:pg14`
- **Port**: 5432 (configurable via `POSTGRES_PORT`)
- **Volume**: `postgres_data` (persists data)
- **Health Check**: Automatically checks if PostgreSQL is ready

### RAGSQL Service

- **Build**: Uses `Dockerfile` in project root
- **Depends on**: PostgreSQL service (waits for health check)
- **Volumes**: 
  - `./schemas:/app/schemas:ro` (mounts your schema files)
- **Environment**: All configuration via environment variables

## Configuration Options

### Environment Variables

All configuration is done via environment variables in `.env` or `docker-compose.yml`:

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | *required* | Your OpenAI API key |
| `POSTGRES_PASSWORD` | *required* | PostgreSQL password |
| `POSTGRES_HOST` | `postgres` | PostgreSQL hostname (use service name in Docker) |
| `POSTGRES_PORT` | `5432` | PostgreSQL port |
| `POSTGRES_DB` | `ragsql` | Database name |
| `POSTGRES_USER` | `postgres` | PostgreSQL username |
| `OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model for SQL generation |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | OpenAI embedding model |
| `SCHEMA_DIR` | `/app/schemas` | Schema directory path |
| `TOP_K` | `5` | Number of schema chunks to retrieve |
| `AUTO_INDEX` | `false` | Auto-index schemas on startup |

### Auto-Initialization

Set `AUTO_INDEX=true` in your `.env` file to automatically index schemas when the container starts:

```bash
AUTO_INDEX=true
```

This will:
1. Wait for PostgreSQL to be ready
2. Initialize the database if needed
3. Index all schemas automatically

## Running Modes

### CLI Mode (Default)

The default command runs the CLI interface:

```bash
docker-compose exec ragsql python main.py "your query here"
```

### API Server Mode

To run as an API server, update `docker-compose.yml`:

```yaml
services:
  ragsql:
    # ... other config ...
    command: python api_server.py
    ports:
      - "8000:8000"
```

Or run it manually:

```bash
docker-compose exec ragsql python api_server.py
```

### API Endpoints

When running in API mode, the following endpoints are available:

- `GET /` - API information
- `GET /health` - Health check
- `POST /api/generate` - Generate SQL from natural language
- `POST /api/index` - Index a schema version
- `GET /api/versions` - List available schema versions

**Example API Usage:**

```bash
# Generate SQL
curl -X POST "http://localhost:8000/api/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How many customers do we have?",
    "validate": true
  }'

# Index schema
curl -X POST "http://localhost:8000/api/index?version=1.0.0"

# List versions
curl "http://localhost:8000/api/versions"
```

## Common Operations

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f ragsql
docker-compose logs -f postgres
```

### Stop Services

```bash
# Stop services (keeps containers)
docker-compose stop

# Stop and remove containers
docker-compose down

# Stop and remove containers + volumes (⚠️ deletes data)
docker-compose down -v
```

### Rebuild After Code Changes

```bash
# Rebuild and restart
docker-compose up -d --build

# Rebuild without cache
docker-compose build --no-cache
```

### Access Container Shell

```bash
# Access RAGSQL container
docker-compose exec ragsql bash

# Access PostgreSQL container
docker-compose exec postgres psql -U postgres -d ragsql
```

### Update Schemas

1. Update schema files in `./schemas/` directory
2. Re-index:
   ```bash
   docker-compose exec ragsql python main.py --index
   ```

## Data Persistence

PostgreSQL data is stored in a Docker volume named `postgres_data`. This persists data even when containers are stopped.

**Backup:**
```bash
docker-compose exec postgres pg_dump -U postgres ragsql > backup.sql
```

**Restore:**
```bash
docker-compose exec -T postgres psql -U postgres ragsql < backup.sql
```

## Production Considerations

### Security

1. **Use strong passwords**: Set a strong `POSTGRES_PASSWORD`
2. **Secure API keys**: Never commit `.env` files
3. **Network security**: Use Docker networks and firewalls
4. **CORS**: Configure CORS in `api_server.py` for production
5. **HTTPS**: Use a reverse proxy (nginx) with SSL certificates

### Performance

1. **Resource limits**: Add resource limits in `docker-compose.yml`:
   ```yaml
   services:
     ragsql:
       deploy:
         resources:
           limits:
             cpus: '2'
             memory: 2G
   ```

2. **Database optimization**: Tune PostgreSQL settings for your workload
3. **Connection pooling**: Consider using PgBouncer for high traffic

### Monitoring

1. **Health checks**: Use `/health` endpoint
2. **Logging**: Configure centralized logging
3. **Metrics**: Add Prometheus metrics if needed

### Scaling

For horizontal scaling:
1. Run multiple RAGSQL instances behind a load balancer
2. Use a shared PostgreSQL instance
3. Consider using Redis for caching

## Troubleshooting

### Database Connection Errors

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Check PostgreSQL logs
docker-compose logs postgres

# Test connection manually
docker-compose exec ragsql python -c "from config import settings; print(settings.postgres_host)"
```

### Schema Not Found

```bash
# Verify schemas are mounted
docker-compose exec ragsql ls -la /app/schemas

# Check schema files exist locally
ls -la ./schemas/
```

### OpenAI API Errors

```bash
# Verify API key is set
docker-compose exec ragsql env | grep OPENAI_API_KEY

# Test API key (from host)
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer YOUR_KEY"
```

### Container Won't Start

```bash
# Check logs
docker-compose logs ragsql

# Rebuild from scratch
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

## Development Workflow

### Local Development with Docker

1. Make code changes locally
2. Rebuild container: `docker-compose up -d --build`
3. Test changes: `docker-compose exec ragsql python main.py "test query"`

### Hot Reload (Development)

For faster iteration, mount code as volume:

```yaml
services:
  ragsql:
    volumes:
      - ./schemas:/app/schemas:ro
      - .:/app  # Mount entire codebase
```

Then use a development server that supports hot reload.

## Next Steps

1. ✅ Set up your `.env` file with API keys
2. ✅ Start services: `docker-compose up -d`
3. ✅ Initialize database: `docker-compose exec ragsql python setup_db.py`
4. ✅ Index schemas: `docker-compose exec ragsql python main.py --index`
5. ✅ Start using RAGSQL!

For more information, see:
- [README.md](README.md) - General project documentation
- [QUICKSTART.md](QUICKSTART.md) - Quick start guide
- [RUN_INSTRUCTIONS.md](RUN_INSTRUCTIONS.md) - Running without Docker

