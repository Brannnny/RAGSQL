"""Configuration management for RAGSQL."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # OpenAI Configuration
    openai_api_key: str
    openai_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"
    vector_dimension: int = 1536
    
    # PostgreSQL Configuration
    # In Docker, use service name 'postgres' as host
    # Can be overridden via POSTGRES_HOST environment variable
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "ragsql"
    postgres_user: str = "postgres"
    postgres_password: str
    
    # Schema Configuration
    schema_dir: str = "schemas"
    
    # Retrieval Configuration
    top_k: int = 5  # Number of schema chunks to retrieve
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


