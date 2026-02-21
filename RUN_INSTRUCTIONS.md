# How to Run RAGSQL

## Step 1: Activate Virtual Environment

```bash
cd /Users/be/RAGSQL
source .venv/bin/activate
```

## Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 3: Configure Environment Variables

Make sure your `.env` file has:
- `OPENAI_API_KEY` - Your OpenAI API key (should start with `sk-`)
- `POSTGRES_PASSWORD` - Your PostgreSQL password
- Other PostgreSQL settings if different from defaults

## Step 4: Set Up PostgreSQL Database

**Option A: If PostgreSQL is already running:**
```bash
python setup_db.py
```

**Option B: If you need to start PostgreSQL:**
```bash
# macOS with Homebrew
brew services start postgresql@14

# Or start manually
pg_ctl -D /usr/local/var/postgres start
```

Then run:
```bash
python setup_db.py
```

## Step 5: Index Your Schema

This loads your schema files into the vector database:
```bash
python main.py --index
```

## Step 6: Generate SQL Queries

**Command line:**
```bash
# Simple query
python main.py "How many customers do we have?"

# With specific schema version
python main.py --version 1.0.0 "Show me all orders"

# Run example script
python example.py
```

**Python code:**
```python
from main import RAGSQL

# Initialize
ragsql = RAGSQL()

# Index schema (if not already done)
ragsql.index_schema()

# Generate SQL
result = ragsql.generate_sql("How many customers do we have?")
print(result['sql'])

# Check validation
if result['validation']['valid']:
    print("✓ SQL is valid!")
else:
    print("✗ Errors:", result['validation']['errors'])

# Cleanup
ragsql.close()
```

## Troubleshooting

### If dependencies fail to install:
```bash
# Try upgrading pip first
pip install --upgrade pip
pip install -r requirements.txt
```

### If PostgreSQL connection fails:
- Check PostgreSQL is running: `pg_isready`
- Verify credentials in `.env` file
- Make sure database exists: `psql -l | grep ragsql`

### If pgvector extension error:
```bash
# Connect to database and run:
psql -d ragsql -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### If OpenAI API errors:
- Verify your API key in `.env` starts with `sk-`
- Check you have credits in your OpenAI account
- Test your key: `curl https://api.openai.com/v1/models -H "Authorization: Bearer YOUR_KEY"`



