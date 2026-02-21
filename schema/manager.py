"""Schema version manager."""
from typing import Optional, List
from .loader import SchemaLoader, SchemaVersion


class SchemaManager:
    """Manages schema versions and provides version-aware access."""
    
    def __init__(self, schema_dir: str = "schemas"):
        """Initialize the schema manager.
        
        Args:
            schema_dir: Directory containing schema YAML files
        """
        self.loader = SchemaLoader(schema_dir)
        self._cache: dict[str, SchemaVersion] = {}
    
    def get_schema(self, version: Optional[str] = None) -> SchemaVersion:
        """Get a schema version.
        
        Args:
            version: Schema version to get. If None, returns the latest.
            
        Returns:
            SchemaVersion object
        """
        if version is None:
            version = self.loader.get_latest_version()
        
        # Cache schema versions
        if version not in self._cache:
            self._cache[version] = self.loader.load_schema(version)
        
        return self._cache[version]
    
    def get_latest_version(self) -> str:
        """Get the latest schema version string."""
        return self.loader.get_latest_version()
    
    def list_versions(self) -> List[str]:
        """List all available schema versions."""
        return self.loader.list_versions()
    
    def clear_cache(self):
        """Clear the schema cache."""
        self._cache.clear()


