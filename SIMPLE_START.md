# Simple Start Guide (No docker-compose needed!)

If you're having trouble with docker-compose installation, use this simple method.

## Step 1: Set up environment

```bash
cd /Users/be/RAGSQL
cp .env.docker.example .env
# Edit .env with your OPENAI_API_KEY and POSTGRES_PASSWORD
```

## Step 2: Use the helper script

I've created a `start.sh` script that handles everything:

```bash
# Initialize database
./start.sh python setup_db.py

# Index schemas
./start.sh python main.py --index

# Generate SQL query
./start.sh python main.py "How many customers do we have?"
```

## Or use Docker commands directly

### Start PostgreSQL:

```bash
docker run -d \
  --name ragsql-postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e POSTGRES_DB=ragsql \
  -p 5432:5432 \
  pgvector/pgvector:pg14
```

### Build RAGSQL:

```bash
docker build -t ragsql .
```

### Initialize and use:

```bash
# Initialize database
docker run --rm --link ragsql-postgres:postgres \
  -e POSTGRES_HOST=postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e POSTGRES_DB=ragsql \
  -e OPENAI_API_KEY=yourkey \
  ragsql python setup_db.py

# Index schemas
docker run --rm --link ragsql-postgres:postgres \
  -v $(pwd)/schemas:/app/schemas:ro \
  -e POSTGRES_HOST=postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e OPENAI_API_KEY=yourkey \
  ragsql python main.py --index

# Generate SQL
docker run --rm --link ragsql-postgres:postgres \
  -v $(pwd)/schemas:/app/schemas:ro \
  -e POSTGRES_HOST=postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e OPENAI_API_KEY=yourkey \
  ragsql python main.py "How many customers do we have?"
```

## Recommended: Install docker-compose binary

The easiest long-term solution is to download the docker-compose binary (no pip needed):

```bash
sudo curl -L "https://github.com/docker/compose/releases/download/v2.24.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
docker-compose --version
```

Then you can use `make setup` and all the Makefile commands!

