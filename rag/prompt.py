"""Prompt engineering for SQL generation."""
from typing import List, Dict, Any


class PromptBuilder:
    """Builds prompts for SQL generation with schema context."""
    
    SYSTEM_PROMPT = """You are an expert SQL query generator. Your task is to generate accurate, 
    safe SQL queries based on natural language questions and the provided database schema.

Guidelines:
1. Only use tables and columns that exist in the provided schema
2. Generate valid SQL syntax for PostgreSQL
3. Use appropriate JOINs when querying related tables
4. Include proper WHERE clauses for filtering
5. Use aggregate functions (COUNT, SUM, AVG, etc.) when appropriate
6. Never generate DROP, DELETE, UPDATE, or INSERT statements unless explicitly requested
7. Always use parameterized queries or safe string formatting
8. Include comments explaining complex logic
9. Return only the SQL query, no additional text

If the query cannot be answered with the provided schema, explain what information is missing."""

    FEW_SHOT_EXAMPLES = [
        {
            "query": "How many customers do we have?",
            "sql": "SELECT COUNT(*) FROM customers;"
        },
        {
            "query": "Show me all orders from the last 30 days",
            "sql": "SELECT * FROM orders WHERE order_date >= CURRENT_DATE - INTERVAL '30 days';"
        },
        {
            "query": "What is the total revenue by customer?",
            "sql": """SELECT 
    c.id,
    c.name,
    SUM(o.total_amount) as total_revenue
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id
GROUP BY c.id, c.name
ORDER BY total_revenue DESC;"""
        }
    ]
    
    def build_prompt(
        self, 
        user_query: str, 
        schema_context: str,
        include_examples: bool = True
    ) -> str:
        """Build a complete prompt for SQL generation.
        
        Args:
            user_query: User's natural language query
            schema_context: Formatted schema context from retriever
            include_examples: Whether to include few-shot examples
            
        Returns:
            Complete prompt string
        """
        prompt_parts = []
        
        # Add system instructions
        prompt_parts.append(self.SYSTEM_PROMPT)
        prompt_parts.append("\n" + "="*50 + "\n")
        
        # Add schema context
        prompt_parts.append("## Database Schema")
        prompt_parts.append(schema_context)
        prompt_parts.append("\n" + "="*50 + "\n")
        
        # Add few-shot examples if requested
        if include_examples:
            prompt_parts.append("## Example Queries")
            for example in self.FEW_SHOT_EXAMPLES:
                prompt_parts.append(f"Query: {example['query']}")
                prompt_parts.append(f"SQL: {example['sql']}")
                prompt_parts.append("")
        
        # Add user query
        prompt_parts.append("## User Query")
        prompt_parts.append(user_query)
        prompt_parts.append("\n## Generated SQL:")
        
        return "\n".join(prompt_parts)
    
    def build_messages(
        self,
        user_query: str,
        schema_context: str,
        include_examples: bool = True
    ) -> List[Dict[str, str]]:
        """Build messages for OpenAI chat API.
        
        Args:
            user_query: User's natural language query
            schema_context: Formatted schema context from retriever
            include_examples: Whether to include few-shot examples
            
        Returns:
            List of message dictionaries for OpenAI API
        """
        user_prompt = self.build_prompt(user_query, schema_context, include_examples)
        
        return [
            {
                "role": "system",
                "content": self.SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]


