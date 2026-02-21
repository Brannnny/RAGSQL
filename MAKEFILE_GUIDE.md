# Makefile Quick Reference

The Makefile provides convenient shortcuts for common RAGSQL operations.

## Quick Start

```bash
# Complete setup (build, start, init DB, index schemas)
make setup

# Generate SQL query
make query Q="How many customers do we have?"

# View logs
make logs
```

## Common Commands

### Docker Operations

```bash
make build          # Build Docker images
make up             # Start all services
make down           # Stop services
make restart        # Restart services
make logs           # View all logs
make logs-app       # View RAGSQL app logs
make logs-db        # View PostgreSQL logs
make ps             # Show running containers
make rebuild        # Rebuild and restart
```

### Database Operations

```bash
make db-init        # Initialize database (create DB, enable pgvector)
make db-shell       # Access PostgreSQL shell
make db-backup      # Backup database
make db-restore FILE=backup.sql  # Restore from backup
```

### Schema Operations

```bash
make index                    # Index latest schema
make index-version VERSION=1.0.0  # Index specific version
make list-versions           # List all schema versions
```

### Query Operations

```bash
make query Q="your query here"
make query-version VERSION=1.0.0 Q="your query"
make example                 # Run example queries
```

### API Server

```bash
make api              # Start API server (foreground)
make api-detached      # Start API server (background)
make api-up           # Start services in API mode
make api-docs         # Open API documentation
```

### Development

```bash
make shell            # Access RAGSQL container shell
make shell-db         # Access PostgreSQL container shell
make install          # Install dependencies locally
make test             # Run tests
make lint             # Run linter
make format           # Format code
```

### Setup & Cleanup

```bash
make setup            # Complete setup (build, start, init, index)
make setup-auto       # Setup with auto-indexing
make clean            # Remove containers and volumes
make clean-all        # Remove everything including images
```

### Status & Info

```bash
make status           # Show service status
make health           # Check service health
make info             # Show system information
```

## Examples

### Complete Workflow

```bash
# 1. Initial setup
make setup

# 2. Generate a query
make query Q="Show me all customers"

# 3. Index a new schema version
make index-version VERSION=1.1.0

# 4. Query with specific version
make query-version VERSION=1.1.0 Q="What products do we have?"

# 5. Start API server
make api-up

# 6. View logs
make logs-app
```

### Development Workflow

```bash
# Make code changes, then rebuild
make rebuild

# Test changes
make query Q="test query"

# Access container to debug
make shell

# Check status
make status
```

### Backup & Restore

```bash
# Backup database
make db-backup

# Restore from backup
make db-restore FILE=backup_20250116_120000.sql
```

## Tips

1. **Use `make help`** to see all available commands
2. **Quotes are important** for queries with spaces: `make query Q="your query here"`
3. **Check status** with `make status` if something isn't working
4. **View logs** with `make logs` to debug issues
5. **Use `make setup`** for a complete first-time setup

## See Also

- [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) - Detailed Docker deployment guide
- [README.md](README.md) - General project documentation
- [QUICKSTART.md](QUICKSTART.md) - Quick start guide

