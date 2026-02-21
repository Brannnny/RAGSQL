# Quick Start Guide - RAGSQL

## Prerequisites Check

✅ **Docker is installed** - You have Docker version 29.2.1

❌ **docker-compose needed** - Install it using one of the methods below

## Step 1: Install docker-compose

Since you're on macOS 12, use one of these methods:

### Method 1: Using pip (Easiest)

```bash
pip3 install docker-compose
```

### Method 2: Download Binary

```bash
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### Verify Installation

```bash
docker-compose --version
```

## Step 2: Set Up Environment

```bash
# Navigate to project
cd /Users/be/RAGSQL

# Copy example environment file
cp .env.docker.example .env

# Edit .env file - you MUST set these:
# OPENAI_API_KEY=your_actual_openai_key_here
# POSTGRES_PASSWORD=your_secure_password_here
```

## Step 3: Start the Project

```bash
# Complete setup (builds, starts, initializes, indexes)
make setup
```

Or if make doesn't work:

```bash
# Build and start
docker-compose up -d --build

# Initialize database
docker-compose exec ragsql python setup_db.py

# Index schemas
docker-compose exec ragsql python main.py --index
```

## Step 4: Use RAGSQL

```bash
# Generate SQL query
make query Q="How many customers do we have?"

# Or directly:
docker-compose exec ragsql python main.py "How many customers do we have?"
```

## Troubleshooting

### If `make` commands don't work:

Use docker-compose directly:
```bash
docker-compose up -d
docker-compose exec ragsql python setup_db.py
docker-compose exec ragsql python main.py --index
docker-compose exec ragsql python main.py "your query"
```

### If docker-compose still not found:

Check if it's installed:
```bash
which docker-compose
```

If not found, install using Method 1 above.

### Check if services are running:

```bash
docker-compose ps
```

### View logs:

```bash
docker-compose logs -f
```

## Important Notes

1. **You don't need Homebrew** - Everything runs in Docker containers
2. **You don't need PostgreSQL installed locally** - It runs in a container
3. **You don't need pgvector installed** - It's included in the Docker image
4. **Just need Docker and docker-compose** - That's it!

## Next Steps

Once everything is running:
- See [MAKEFILE_GUIDE.md](MAKEFILE_GUIDE.md) for all available commands
- See [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) for detailed deployment info
- See [README.md](README.md) for general documentation

