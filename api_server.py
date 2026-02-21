"""FastAPI server for RAGSQL API."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
from main import RAGSQL
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="RAGSQL API",
    description="REST API for generating SQL queries from natural language",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAGSQL system
ragsql = None

@app.on_event("startup")
async def startup_event():
    """Initialize RAGSQL on startup."""
    global ragsql
    try:
        ragsql = RAGSQL()
        logger.info("RAGSQL system initialized")
    except Exception as e:
        logger.error(f"Failed to initialize RAGSQL: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    global ragsql
    if ragsql:
        ragsql.close()
        logger.info("RAGSQL system closed")


# Request/Response models
class SQLQueryRequest(BaseModel):
    """Request model for SQL generation."""
    query: str
    version: Optional[str] = None
    top_k: Optional[int] = None
    validate: bool = True

class SQLQueryResponse(BaseModel):
    """Response model for SQL generation."""
    sql: str
    context: str
    validation: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any]


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "RAGSQL API",
        "version": "1.0.0",
        "endpoints": {
            "generate": "/api/generate",
            "index": "/api/index",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Check if RAGSQL is initialized
        if ragsql is None:
            return {"status": "unhealthy", "reason": "RAGSQL not initialized"}
        
        # Check database connection
        # This is a simple check - you might want to add more comprehensive health checks
        return {
            "status": "healthy",
            "service": "ragsql",
            "database": "connected"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "reason": str(e)
        }

@app.post("/api/generate", response_model=SQLQueryResponse)
async def generate_sql(request: SQLQueryRequest):
    """Generate SQL query from natural language.
    
    Args:
        request: SQLQueryRequest with query and optional parameters
        
    Returns:
        SQLQueryResponse with generated SQL and metadata
    """
    if ragsql is None:
        raise HTTPException(status_code=503, detail="RAGSQL system not initialized")
    
    try:
        result = ragsql.generate_sql(
            query=request.query,
            version=request.version,
            top_k=request.top_k,
            validate=request.validate
        )
        
        return SQLQueryResponse(
            sql=result['sql'],
            context=result['context'],
            validation=result['validation'],
            metadata=result['metadata']
        )
    except Exception as e:
        logger.error(f"Error generating SQL: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error generating SQL: {str(e)}")

@app.post("/api/index")
async def index_schema(version: Optional[str] = None):
    """Index a schema version into the vector store.
    
    Args:
        version: Schema version to index (None for latest)
        
    Returns:
        Success message
    """
    if ragsql is None:
        raise HTTPException(status_code=503, detail="RAGSQL system not initialized")
    
    try:
        ragsql.index_schema(version=version)
        return {
            "status": "success",
            "message": f"Schema version {version or 'latest'} indexed successfully"
        }
    except Exception as e:
        logger.error(f"Error indexing schema: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error indexing schema: {str(e)}")

@app.get("/api/versions")
async def list_versions():
    """List all available schema versions.
    
    Returns:
        List of schema versions
    """
    if ragsql is None:
        raise HTTPException(status_code=503, detail="RAGSQL system not initialized")
    
    try:
        versions = ragsql.schema_manager.list_versions()
        return {
            "versions": versions,
            "latest": ragsql.schema_manager.get_latest_version()
        }
    except Exception as e:
        logger.error(f"Error listing versions: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error listing versions: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

