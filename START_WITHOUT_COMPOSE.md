# Starting RAGSQL Without docker-compose

If you're having trouble installing docker-compose, you can run RAGSQL using Docker commands directly!

## Quick Start (No docker-compose needed)

### Step 1: Set up environment

```bash
cd /Users/be/RAGSQL

# Create .env file if it doesn't exist
cp .env.docker.example .env

# Edit .env with your credentials:
# OPENAI_API_KEY=your_key
# POSTGRES_PASSWORD=your_password
```

### Step 2: Start PostgreSQL

```bash
docker run -d \
  --name ragsql-postgres \
  -e POSTGRES_PASSWORD=$(grep POSTGRES_PASSWORD .env | cut -d '=' -f2) \
  -e POSTGRES_DB=ragsql \
  -p 5432:5432 \
  pgvector/pgvector:pg14
```

Or manually set the password:
```bash
docker run -d \
  --name ragsql-postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e POSTGRES_DB=ragsql \
  -p 5432:5432 \
  pgvector/pgvector:pg14
```

### Step 3: Build RAGSQL image

```bash
docker build -t ragsql .
```

### Step 4: Initialize database

```bash
docker run --rm \
  --link ragsql-postgres:postgres \
  -e POSTGRES_HOST=postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e POSTGRES_DB=ragsql \
  -e POSTGRES_USER=postgres \
  -e OPENAI_API_KEY=$(grep OPENAI_API_KEY .env | cut -d '=' -f2) \
  ragsql python setup_db.py
```

### Step 5: Index schemas

```bash
docker run --rm \
  --link ragsql-postgres:postgres \
  -v $(pwd)/schemas:/app/schemas:ro \
  -e POSTGRES_HOST=postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e POSTGRES_DB=ragsql \
  -e POSTGRES_USER=postgres \
  -e OPENAI_API_KEY=$(grep OPENAI_API_KEY .env | cut -d '=' -f2) \
  ragsql python main.py --index
```

### Step 6: Generate SQL queries

```bash
docker run --rm \
  --link ragsql-postgres:postgres \
  -v $(pwd)/schemas:/app/schemas:ro \
  -e POSTGRES_HOST=postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e POSTGRES_DB=ragsql \
  -e POSTGRES_USER=postgres \
  -e OPENAI_API_KEY=$(grep OPENAI_API_KEY .env | cut -d '=' -f2) \
  ragsql python main.py "How many customers do we have?"
```

## Easier: Use a Shell Script

Create a helper script to make this easier:

```bash
# Create a simple script
cat > run_ragsql.sh << 'EOF'
#!/bin/bash
source .env
docker run --rm \
  --link ragsql-postgres:postgres \
  -v $(pwd)/schemas:/app/schemas:ro \
  -e POSTGRES_HOST=postgres \
  -e POSTGRES_PASSWORD=$POSTGRES_PASSWORD \
  -e POSTGRES_DB=ragsql \
  -e POSTGRES_USER=postgres \
  -e OPENAI_API_KEY=$OPENAI_API_KEY \
  ragsql python main.py "$@"
EOF

chmod +x run_ragsql.sh

# Then use it:
./run_ragsql.sh "How many customers do we have?"
```

## Alternative: Install docker-compose Binary (No pip needed)

Download the binary directly:

```bash
# Download docker-compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.24.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# Make it executable
sudo chmod +x /usr/local/bin/docker-compose

# Verify
docker-compose --version
```

This doesn't require pip or any Python packages!

## Check Docker Compose Plugin

Some Docker installations include compose as a plugin. Try:

```bash
docker compose version
```

If that works, we can update commands to use `docker compose` instead of `docker-compose`.

