# RAGSQL

A Retrieval-Augmented Generation (RAG) system for SQL query generation with schema versioning. This system dynamically retrieves relevant schema information for each user query to ensure reliable and accurate LLM outputs as the database evolves.

## Features

- **Schema Versioning**: Track and manage multiple versions of your database schema
- **Vector-based Retrieval**: Use PostgreSQL with pgvector for semantic search of schema information
- **OpenAI Integration**: Leverage OpenAI embeddings and LLM for SQL generation
- **SQL Validation**: Validate generated SQL against schema and safety checks
- **Dynamic Context**: Automatically retrieve relevant schema chunks for each query

## Architecture

```
User Query
    ↓
[Retrieve] → Embed query → Search vector store → Get relevant schema chunks
    ↓
[Prompt] → Format schema context → Build prompt with examples
    ↓
[Generate] → Call OpenAI LLM → Generate SQL query
    ↓
[Validate] → Check syntax → Verify against schema → Safety checks
    ↓
Return SQL Query
```

## Prerequisites

1. **PostgreSQL** (version 12+) with **pgvector** extension
2. **Python** 3.8+
3. **OpenAI API Key**

**OR use Docker** (recommended - includes everything):
- Docker and Docker Compose
- OpenAI API Key

## Quick Start with Docker

The easiest way to get started is using Docker:

**Using Makefile (Recommended):**
```bash
# 1. Set up environment variables
cp .env.docker.example .env
# Edit .env with your OPENAI_API_KEY and POSTGRES_PASSWORD

# 2. Complete setup (build, start, init DB, index schemas)
make setup

# 3. Generate SQL
make query Q="How many customers do we have?"
```

**Or using Docker Compose directly:**
```bash
# 1. Set up environment variables
cp .env.docker.example .env
# Edit .env with your OPENAI_API_KEY and POSTGRES_PASSWORD

# 2. Start services
docker-compose up -d

# 3. Initialize database and index schemas
docker-compose exec ragsql python setup_db.py
docker-compose exec ragsql python main.py --index

# 4. Generate SQL
docker-compose exec ragsql python main.py "How many customers do we have?"
```

For detailed Docker deployment instructions, see [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md).  
For Makefile commands, see [MAKEFILE_GUIDE.md](MAKEFILE_GUIDE.md) or run `make help`.

## Installation (Without Docker)

### Installing pgvector

```bash
# On macOS with Homebrew
brew install pgvector

# On Ubuntu/Debian
sudo apt-get install postgresql-14-pgvector

# Or compile from source
git clone --branch v0.5.1 https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install
```

## Installation

1. **Clone or navigate to the project directory:**
```bash
cd RAGSQL
```

2. **Create a virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env with your configuration
```

Required environment variables:
- `OPENAI_API_KEY`: Your OpenAI API key
- `POSTGRES_HOST`: PostgreSQL host (default: localhost)
- `POSTGRES_PORT`: PostgreSQL port (default: 5432)
- `POSTGRES_DB`: Database name (default: ragsql)
- `POSTGRES_USER`: PostgreSQL username
- `POSTGRES_PASSWORD`: PostgreSQL password

5. **Set up the database:**
```bash
python setup_db.py
```

## Usage

### Basic Usage

```python
from main import RAGSQL

# Initialize the system
ragsql = RAGSQL()

# Index a schema version (do this once or when schema changes)
ragsql.index_schema(version="1.0.0")

# Generate SQL from natural language
result = ragsql.generate_sql("How many customers do we have?")

print(result['sql'])
# Output: SELECT COUNT(*) FROM customers;

# Check validation
if result['validation']['valid']:
    print("SQL is valid!")
else:
    print("Errors:", result['validation']['errors'])

# Cleanup
ragsql.close()
```

### Command Line Usage

```bash
# Index the latest schema
python main.py --index

# Generate SQL from query
python main.py "Show me all orders from the last 30 days"

# Generate SQL with specific schema version
python main.py --version 1.0.0 "What is the total revenue by customer?"
```

### Schema Format

Schemas are defined in YAML files in the `schemas/` directory. Example:

```yaml
version: "1.0.0"
description: "Initial schema version"
created_at: "2025-01-01T00:00:00"

tables:
  customers:
    description: "Customer information table"
    columns:
      - name: id
        type: INTEGER
        primary_key: true
        nullable: false
        description: "Unique customer identifier"
      - name: name
        type: VARCHAR(255)
        nullable: false
        description: "Customer full name"
    relationships:
      id: "orders.customer_id"
```

## Project Structure

```
RAGSQL/
├── config.py              # Configuration management
├── main.py                # Main orchestration pipeline
├── setup_db.py            # Database setup script
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── schema/
│   ├── __init__.py
│   ├── loader.py          # Schema loading and parsing
│   └── manager.py         # Schema version management
├── rag/
│   ├── __init__.py
│   ├── embed.py           # OpenAI embeddings
│   ├── store.py           # PostgreSQL vector store
│   ├── retrieve.py        # Schema retrieval system
│   ├── prompt.py          # Prompt engineering
│   ├── generate.py        # SQL generation with OpenAI
│   └── validate.py        # SQL validation
└── schemas/
    ├── v1.0.0.yaml        # Schema version 1.0.0
    └── v1.1.0.yaml        # Schema version 1.1.0
```

## How It Works

1. **Schema Indexing**: When you index a schema, it's broken down into chunks (tables, columns, relationships) and embedded using OpenAI's embedding model. These embeddings are stored in PostgreSQL with pgvector.

2. **Query Processing**: When a user asks a question:
   - The query is embedded
   - Similar schema chunks are retrieved using cosine similarity
   - Relevant schema information is formatted as context

3. **SQL Generation**: The LLM receives:
   - System instructions for SQL generation
   - Retrieved schema context
   - Few-shot examples
   - User's natural language query

4. **Validation**: Generated SQL is validated for:
   - Syntax correctness
   - Schema compliance
   - Safety (no dangerous operations)
   - SQL injection patterns

## Configuration

Edit `config.py` or set environment variables to customize:

- `top_k`: Number of schema chunks to retrieve (default: 5)
- `openai_model`: LLM model to use (default: gpt-4o-mini)
- `embedding_model`: Embedding model (default: text-embedding-3-small)
- `vector_dimension`: Embedding dimension (default: 1536)

## Schema Versioning

The system supports multiple schema versions:

- Each version is stored in a separate YAML file: `schemas/v{VERSION}.yaml`
- Versions are indexed independently in the vector store
- You can query against specific versions or use the latest
- Schema changes are tracked with version numbers and timestamps

## Examples

### Example 1: Simple Count Query
```python
result = ragsql.generate_sql("How many customers do we have?")
# Generates: SELECT COUNT(*) FROM customers;
```

### Example 2: Join Query
```python
result = ragsql.generate_sql("What is the total revenue by customer?")
# Generates: SELECT c.id, c.name, SUM(o.total_amount) as total_revenue
#           FROM customers c
#           LEFT JOIN orders o ON c.id = o.customer_id
#           GROUP BY c.id, c.name
#           ORDER BY total_revenue DESC;
```

### Example 3: Filtered Query
```python
result = ragsql.generate_sql("Show me all orders from the last 30 days")
# Generates: SELECT * FROM orders 
#           WHERE order_date >= CURRENT_DATE - INTERVAL '30 days';
```

## Troubleshooting

### pgvector Extension Not Found
Make sure pgvector is installed in your PostgreSQL instance:
```sql
CREATE EXTENSION vector;
```

### Connection Errors
Check your `.env` file has correct PostgreSQL credentials.

### OpenAI API Errors
Verify your `OPENAI_API_KEY` is set correctly in `.env`.

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.


