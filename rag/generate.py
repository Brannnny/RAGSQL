"""SQL generation using OpenAI LLM."""
from openai import OpenAI
from typing import Optional, Dict, Any
from config import settings
from rag.prompt import PromptBuilder


class SQLGenerator:
    """Generates SQL queries using OpenAI LLM."""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """Initialize the SQL generator.
        
        Args:
            api_key: OpenAI API key. If None, uses settings.
            model: OpenAI model name. If None, uses settings.
        """
        self.client = OpenAI(api_key=api_key or settings.openai_api_key)
        self.model = model or settings.openai_model
        self.prompt_builder = PromptBuilder()
    
    def generate(
        self,
        user_query: str,
        schema_context: str,
        temperature: float = 0.1,
        max_tokens: int = 1000
    ) -> Dict[str, Any]:
        """Generate SQL query from natural language.
        
        Args:
            user_query: User's natural language query
            schema_context: Formatted schema context
            temperature: Sampling temperature (lower = more deterministic)
            max_tokens: Maximum tokens in response
            
        Returns:
            Dictionary with 'sql', 'reasoning', and 'metadata'
        """
        messages = self.prompt_builder.build_messages(
            user_query=user_query,
            schema_context=schema_context,
            include_examples=True
        )
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        sql_text = response.choices[0].message.content.strip()
        
        # Extract SQL from response (handle cases where LLM adds explanation)
        sql = self._extract_sql(sql_text)
        
        return {
            'sql': sql,
            'raw_response': sql_text,
            'model': self.model,
            'usage': {
                'prompt_tokens': response.usage.prompt_tokens,
                'completion_tokens': response.usage.completion_tokens,
                'total_tokens': response.usage.total_tokens
            }
        }
    
    def _extract_sql(self, text: str) -> str:
        """Extract SQL query from LLM response.
        
        Args:
            text: Raw LLM response
            
        Returns:
            Extracted SQL query
        """
        # Remove markdown code blocks if present
        if "```sql" in text:
            start = text.find("```sql") + 6
            end = text.find("```", start)
            if end != -1:
                return text[start:end].strip()
        elif "```" in text:
            start = text.find("```") + 3
            end = text.find("```", start)
            if end != -1:
                return text[start:end].strip()
        
        # Look for SQL keywords to find the query
        lines = text.split('\n')
        sql_lines = []
        in_sql = False
        
        for line in lines:
            stripped = line.strip().upper()
            # Check if line starts with SQL keyword
            if any(stripped.startswith(kw) for kw in ['SELECT', 'WITH', 'INSERT', 'UPDATE', 'DELETE']):
                in_sql = True
            
            if in_sql:
                sql_lines.append(line)
                # Stop at semicolon or if we hit non-SQL content
                if ';' in line:
                    break
        
        if sql_lines:
            return '\n'.join(sql_lines).strip()
        
        # Fallback: return the whole text
        return text.strip()


