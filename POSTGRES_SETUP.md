# PostgreSQL Setup Guide for RAGSQL

## The Problem
You're getting a "Connection refused" error because PostgreSQL is not running or not installed.

## Solution: Install and Start PostgreSQL

### Option 1: Install PostgreSQL with Homebrew (Recommended for macOS)

```bash
# Install PostgreSQL
brew install postgresql@14

# Install pgvector extension
brew install pgvector

# Start PostgreSQL service
brew services start postgresql@14

# Verify it's running
pg_isready
```

### Option 2: Use Docker (Easiest - Includes pgvector)

```bash
# Run PostgreSQL with pgvector in Docker
docker run -d \
  --name ragsql-postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e POSTGRES_DB=ragsql \
  -p 5432:5432 \
  pgvector/pgvector:pg14

# Verify it's running
docker ps | grep ragsql-postgres
```

**If using Docker, update your `.env` file:**
```
POSTGRES_PASSWORD=yourpassword
```

### Option 3: Install PostgreSQL.app (GUI for macOS)

1. Download from: https://postgresapp.com/
2. Install and launch the app
3. Click "Initialize" to create a new server
4. The default port is 5432

## After Installation

### 1. Update your `.env` file

Make sure your `.env` file has the correct PostgreSQL password:

```bash
# If you used Homebrew with default settings:
POSTGRES_USER=your_mac_username
POSTGRES_PASSWORD=  # Usually empty for local dev

# If you used Docker:
POSTGRES_PASSWORD=yourpassword

# If you used PostgreSQL.app:
POSTGRES_USER=postgres
POSTGRES_PASSWORD=  # Usually empty, or check PostgreSQL.app settings
```

### 2. Test the connection

```bash
# Try connecting manually
psql -h localhost -U postgres -d postgres

# Or if using your Mac username:
psql -h localhost -U $USER -d postgres
```

### 3. Run setup_db.py again

```bash
cd /Users/be/RAGSQL
source .venv/bin/activate
python setup_db.py
```

## Troubleshooting

### If PostgreSQL is installed but not running:

```bash
# Start PostgreSQL (Homebrew)
brew services start postgresql@14

# Or start manually
pg_ctl -D /usr/local/var/postgres start

# Or if using PostgreSQL.app, just launch the app
```

### If you get "role does not exist" error:

```bash
# Create a postgres user
createuser -s postgres

# Or use your current user
psql -d postgres -c "CREATE USER postgres WITH SUPERUSER;"
```

### If port 5432 is already in use:

```bash
# Check what's using the port
lsof -i :5432

# You can change the port in .env:
POSTGRES_PORT=5433
```

### Verify PostgreSQL is running:

```bash
# Check if PostgreSQL is listening
lsof -i :5432

# Or test connection
pg_isready -h localhost -p 5432
```

## Quick Start (Docker - Recommended)

If you want the fastest setup with pgvector included:

```bash
# 1. Start PostgreSQL with pgvector
docker run -d \
  --name ragsql-postgres \
  -e POSTGRES_PASSWORD=ragsql123 \
  -e POSTGRES_DB=ragsql \
  -p 5432:5432 \
  pgvector/pgvector:pg14

# 2. Update .env file
echo "POSTGRES_PASSWORD=ragsql123" >> .env

# 3. Run setup
python setup_db.py
```

## Next Steps

Once PostgreSQL is running:

1. ✅ Run `python setup_db.py` - This creates the database and enables pgvector
2. ✅ Run `python main.py --index` - This indexes your schemas
3. ✅ Run `python main.py "your query"` - Generate SQL queries!



