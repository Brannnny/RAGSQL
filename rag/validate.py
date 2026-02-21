"""SQL validation and safety checks."""
import sqlparse
from typing import Dict, Any, List, Optional
from schema.manager import SchemaManager


class SQLValidator:
    """Validates generated SQL queries."""
    
    # Dangerous SQL keywords that should be restricted
    DANGEROUS_KEYWORDS = {
        'DROP', 'TRUNCATE', 'ALTER', 'CREATE', 'GRANT', 'REVOKE'
    }
    
    # Allowed keywords for read-only queries
    ALLOWED_KEYWORDS = {
        'SELECT', 'WITH', 'FROM', 'WHERE', 'JOIN', 'INNER', 'LEFT', 'RIGHT',
        'FULL', 'OUTER', 'ON', 'GROUP', 'BY', 'ORDER', 'HAVING', 'LIMIT',
        'OFFSET', 'UNION', 'INTERSECT', 'EXCEPT', 'DISTINCT', 'AS', 'AND',
        'OR', 'NOT', 'IN', 'EXISTS', 'LIKE', 'ILIKE', 'BETWEEN', 'IS', 'NULL',
        'COUNT', 'SUM', 'AVG', 'MAX', 'MIN', 'CASE', 'WHEN', 'THEN', 'ELSE', 'END'
    }
    
    def __init__(self, schema_manager: Optional[SchemaManager] = None):
        """Initialize the validator.
        
        Args:
            schema_manager: Schema manager for validation against schema
        """
        self.schema_manager = schema_manager or SchemaManager()
    
    def validate(
        self, 
        sql: str, 
        version: Optional[str] = None,
        allow_write: bool = False
    ) -> Dict[str, Any]:
        """Validate a SQL query.
        
        Args:
            sql: SQL query to validate
            version: Schema version to validate against (None for latest)
            allow_write: Whether to allow write operations
            
        Returns:
            Dictionary with 'valid', 'errors', 'warnings', and 'info'
        """
        errors = []
        warnings = []
        info = []
        
        # Parse SQL
        try:
            parsed = sqlparse.parse(sql)
            if not parsed:
                errors.append("Empty or invalid SQL query")
                return self._build_result(False, errors, warnings, info)
            
            statements = parsed[0].tokens
        except Exception as e:
            errors.append(f"SQL parsing error: {str(e)}")
            return self._build_result(False, errors, warnings, info)
        
        # Check for dangerous keywords
        sql_upper = sql.upper()
        for keyword in self.DANGEROUS_KEYWORDS:
            if keyword in sql_upper and not allow_write:
                errors.append(f"Dangerous keyword '{keyword}' detected. Write operations are not allowed.")
        
        # Basic syntax validation
        if not sql.strip().endswith(';'):
            warnings.append("SQL query should end with semicolon")
        
        # Check for common SQL injection patterns
        if self._check_sql_injection(sql):
            errors.append("Potential SQL injection detected")
        
        # Validate against schema if available
        schema_validation = self._validate_against_schema(sql, version)
        if schema_validation['errors']:
            errors.extend(schema_validation['errors'])
        if schema_validation['warnings']:
            warnings.extend(schema_validation['warnings'])
        if schema_validation['info']:
            info.extend(schema_validation['info'])
        
        is_valid = len(errors) == 0
        
        return self._build_result(is_valid, errors, warnings, info)
    
    def _check_sql_injection(self, sql: str) -> bool:
        """Check for common SQL injection patterns.
        
        Args:
            sql: SQL query to check
            
        Returns:
            True if potential injection detected
        """
        dangerous_patterns = [
            '--',  # SQL comment
            ';--',  # Statement termination with comment
            '/*',   # Multi-line comment
            'xp_',  # Extended stored procedures
            'exec(', # Execution
            'sp_',  # Stored procedures
        ]
        
        sql_lower = sql.lower()
        for pattern in dangerous_patterns:
            if pattern in sql_lower:
                # Allow comments in specific contexts (like -- explanation)
                if pattern == '--' and sql_lower.count('--') == 1:
                    continue
                return True
        
        return False
    
    def _validate_against_schema(
        self, 
        sql: str, 
        version: Optional[str]
    ) -> Dict[str, List[str]]:
        """Validate SQL against the schema.
        
        Args:
            sql: SQL query
            version: Schema version
            
        Returns:
            Dictionary with 'errors', 'warnings', and 'info' lists
        """
        errors = []
        warnings = []
        info = []
        
        try:
            schema = self.schema_manager.get_schema(version)
            tables = schema.get_all_table_names()
            
            # Extract table names from SQL (simple heuristic)
            sql_upper = sql.upper()
            for table in tables:
                if table.upper() in sql_upper:
                    info.append(f"Query references table: {table}")
            
            # Check for potential invalid table references
            # This is a simple check - could be enhanced with proper SQL parsing
            import re
            from_clause = re.search(r'FROM\s+(\w+)', sql_upper)
            if from_clause:
                table_name = from_clause.group(1).lower()
                if table_name not in [t.lower() for t in tables]:
                    warnings.append(f"Table '{table_name}' not found in schema")
        
        except Exception as e:
            warnings.append(f"Could not validate against schema: {str(e)}")
        
        return {
            'errors': errors,
            'warnings': warnings,
            'info': info
        }
    
    def _build_result(
        self, 
        valid: bool, 
        errors: List[str], 
        warnings: List[str], 
        info: List[str]
    ) -> Dict[str, Any]:
        """Build validation result dictionary.
        
        Args:
            valid: Whether validation passed
            errors: List of error messages
            warnings: List of warning messages
            info: List of info messages
            
        Returns:
            Validation result dictionary
        """
        return {
            'valid': valid,
            'errors': errors,
            'warnings': warnings,
            'info': info,
            'has_errors': len(errors) > 0,
            'has_warnings': len(warnings) > 0
        }


