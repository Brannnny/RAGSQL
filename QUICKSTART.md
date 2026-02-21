# RAGSQL Quick Start Guide

## Prerequisites Setup

### 1. Install PostgreSQL with pgvector

**macOS:**
```bash
brew install postgresql@14
brew install pgvector
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install postgresql-14 postgresql-14-pgvector
```

**Or use Docker:**
```bash
docker run -d \
  --name ragsql-postgres \
  -e POSTGRES_PASSWORD=yourpassword \
  -e POSTGRES_DB=ragsql \
  -p 5432:5432 \
  pgvector/pgvector:pg14
```

### 2. Install Python Dependencies

```bash
cd RAGSQL
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your settings:
# - OPENAI_API_KEY (required)
# - PostgreSQL credentials
```

### 4. Set Up Database

```bash
python setup_db.py
```

This will:
- Create the `ragsql` database
- Enable the pgvector extension

## Basic Usage

### Index a Schema

```bash
python main.py --index
```

This indexes the latest schema version into the vector store.

### Generate SQL

```bash
python main.py "How many customers do we have?"
```

### Use Specific Schema Version

```bash
python main.py --version 1.0.0 "Show me all orders"
```

### Run Example Script

```bash
python example.py
```

## Python API Usage

```python
from main import RAGSQL

# Initialize
ragsql = RAGSQL()

# Index schema
ragsql.index_schema(version="1.0.0")

# Generate SQL
result = ragsql.generate_sql("How many customers do we have?")
print(result['sql'])

# Check validation
if result['validation']['valid']:
    print("SQL is valid!")

# Cleanup
ragsql.close()
```

## Troubleshooting

### pgvector Extension Error

If you get an error about pgvector extension:
```sql
-- Connect to your database and run:
CREATE EXTENSION vector;
```

### Connection Errors

- Verify PostgreSQL is running: `pg_isready`
- Check `.env` file has correct credentials
- Ensure database exists: `psql -l | grep ragsql`

### OpenAI API Errors

- Verify `OPENAI_API_KEY` is set in `.env`
- Check your OpenAI account has credits
- Verify API key is valid

## Next Steps

1. Add your own schema files to `schemas/` directory
2. Index your schemas: `python main.py --index`
3. Start generating SQL queries!
4. Customize prompts in `rag/prompt.py` for your use case


