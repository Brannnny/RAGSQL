"""Schema loading and parsing utilities."""
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime


class Column(BaseModel):
    """Represents a database column."""
    name: str
    type: Optional[str] = None
    description: Optional[str] = None
    nullable: bool = True
    primary_key: bool = False
    foreign_key: Optional[str] = None  # References table.column


class Table(BaseModel):
    """Represents a database table."""
    name: str
    columns: List[Column]
    description: Optional[str] = None
    relationships: Optional[Dict[str, str]] = None  # {column: "table.column"}


class SchemaVersion(BaseModel):
    """Represents a schema version."""
    version: str
    created_at: Optional[datetime] = None
    description: Optional[str] = None
    tables: Dict[str, Table] = Field(default_factory=dict)
    
    def get_table(self, table_name: str) -> Optional[Table]:
        """Get a table by name."""
        return self.tables.get(table_name)
    
    def get_all_table_names(self) -> List[str]:
        """Get all table names in this schema version."""
        return list(self.tables.keys())
    
    def to_text_chunks(self) -> List[Dict[str, Any]]:
        """Convert schema to text chunks for embedding."""
        chunks = []
        
        # Create chunks for each table
        for table_name, table in self.tables.items():
            # Table-level chunk
            table_info = f"Table: {table_name}\n"
            if table.description:
                table_info += f"Description: {table.description}\n"
            table_info += "Columns:\n"
            
            for col in table.columns:
                col_info = f"  - {col.name}"
                if col.type:
                    col_info += f" ({col.type})"
                if col.primary_key:
                    col_info += " [PRIMARY KEY]"
                if col.foreign_key:
                    col_info += f" [FOREIGN KEY -> {col.foreign_key}]"
                if col.description:
                    col_info += f" - {col.description}"
                if not col.nullable:
                    col_info += " [NOT NULL]"
                table_info += col_info + "\n"
            
            if table.relationships:
                table_info += "Relationships:\n"
                for col, ref in table.relationships.items():
                    table_info += f"  - {col} -> {ref}\n"
            
            chunks.append({
                "type": "table",
                "table_name": table_name,
                "version": self.version,
                "content": table_info.strip(),
                "metadata": {
                    "table": table_name,
                    "version": self.version,
                    "column_count": len(table.columns)
                }
            })
            
            # Column-level chunks for better granularity
            for col in table.columns:
                col_chunk = f"Column: {table_name}.{col.name}\n"
                if col.type:
                    col_chunk += f"Type: {col.type}\n"
                if col.description:
                    col_chunk += f"Description: {col.description}\n"
                if col.primary_key:
                    col_chunk += "Primary Key: Yes\n"
                if col.foreign_key:
                    col_chunk += f"Foreign Key: {col.foreign_key}\n"
                if not col.nullable:
                    col_chunk += "Nullable: No\n"
                
                chunks.append({
                    "type": "column",
                    "table_name": table_name,
                    "column_name": col.name,
                    "version": self.version,
                    "content": col_chunk.strip(),
                    "metadata": {
                        "table": table_name,
                        "column": col.name,
                        "version": self.version,
                        "type": col.type
                    }
                })
        
        return chunks


class SchemaLoader:
    """Loads and parses schema YAML files."""
    
    def __init__(self, schema_dir: str = "schemas"):
        """Initialize the schema loader.
        
        Args:
            schema_dir: Directory containing schema YAML files
        """
        self.schema_dir = Path(schema_dir)
        self.schema_dir.mkdir(exist_ok=True)
    
    def load_schema(self, version: Optional[str] = None) -> SchemaVersion:
        """Load a schema version from YAML file.
        
        Args:
            version: Schema version to load. If None, loads the latest.
            
        Returns:
            SchemaVersion object
        """
        if version is None:
            version = self.get_latest_version()
        
        schema_file = self.schema_dir / f"v{version}.yaml"
        if not schema_file.exists():
            raise FileNotFoundError(f"Schema version {version} not found at {schema_file}")
        
        with open(schema_file, 'r') as f:
            data = yaml.safe_load(f)
        
        return self._parse_schema(data)
    
    def _parse_schema(self, data: Dict) -> SchemaVersion:
        """Parse YAML data into SchemaVersion object."""
        version = data.get("version", "unknown")
        description = data.get("description")
        created_at_str = data.get("created_at")
        created_at = None
        if created_at_str:
            try:
                created_at = datetime.fromisoformat(created_at_str)
            except:
                pass
        
        tables = {}
        for table_name, table_data in data.get("tables", {}).items():
            columns = []
            
            # Handle different column formats
            if isinstance(table_data.get("columns"), list):
                for col_data in table_data["columns"]:
                    if isinstance(col_data, str):
                        # Simple format: just column name
                        columns.append(Column(name=col_data))
                    elif isinstance(col_data, dict):
                        # Detailed format: {name: ..., type: ..., ...}
                        columns.append(Column(**col_data))
            
            table = Table(
                name=table_name,
                columns=columns,
                description=table_data.get("description"),
                relationships=table_data.get("relationships")
            )
            tables[table_name] = table
        
        return SchemaVersion(
            version=version,
            created_at=created_at,
            description=description,
            tables=tables
        )
    
    def get_latest_version(self) -> str:
        """Get the latest schema version."""
        schema_files = list(self.schema_dir.glob("v*.yaml"))
        if not schema_files:
            raise FileNotFoundError(f"No schema files found in {self.schema_dir}")
        
        # Extract versions and sort
        versions = []
        for f in schema_files:
            # Extract version from filename like "v1.0.0.yaml"
            version_str = f.stem[1:]  # Remove 'v' prefix
            versions.append(version_str)
        
        # Simple version comparison (can be improved)
        versions.sort(reverse=True)
        return versions[0]
    
    def list_versions(self) -> List[str]:
        """List all available schema versions."""
        schema_files = list(self.schema_dir.glob("v*.yaml"))
        versions = []
        for f in schema_files:
            versions.append(f.stem[1:])
        return sorted(versions, reverse=True)


