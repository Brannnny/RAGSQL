# Installing docker-compose on macOS 12

Since you're using Docker, you don't need Homebrew or to install PostgreSQL locally. Everything runs in containers!

## Install docker-compose

### Option 1: Using pip (Recommended for macOS 12)

```bash
# Install docker-compose using pip
pip3 install docker-compose

# Or if you have a virtual environment
python3 -m pip install docker-compose
```

### Option 2: Download Binary Directly

```bash
# Download docker-compose binary
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# Make it executable
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker-compose --version
```

### Option 3: Use Docker Compose Plugin (if your Docker version supports it)

Some newer Docker versions include compose as a plugin. Try:
```bash
docker compose version
```

If that works, we can update the Makefile to use `docker compose` instead of `docker-compose`.

## Verify Installation

After installing, verify it works:
```bash
docker-compose --version
```

## Alternative: Use Docker Commands Directly

If you can't install docker-compose, you can use Docker commands directly:

```bash
# Build image
docker build -t ragsql .

# Run PostgreSQL
docker run -d \
  --name ragsql-postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e POSTGRES_DB=ragsql \
  -p 5432:5432 \
  pgvector/pgvector:pg14

# Run RAGSQL (after setting up .env)
docker run -it --rm \
  --link ragsql-postgres:postgres \
  -e POSTGRES_HOST=postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e OPENAI_API_KEY=yourkey \
  -v $(pwd)/schemas:/app/schemas:ro \
  ragsql python main.py --index
```

But using docker-compose is much easier!

