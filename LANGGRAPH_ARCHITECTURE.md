# LangGraph Integration Architecture for RAGSQL

This document outlines how LangGraph can be applied to enhance the RAGSQL architecture with stateful, multi-step workflows, conditional routing, and advanced error handling.

## Table of Contents
1. [What is LangGraph?](#what-is-langgraph)
2. [Why LangGraph for RAGSQL?](#why-langgraph-for-ragsql)
3. [LangGraph Architecture Overview](#langgraph-architecture-overview)
4. [State Management](#state-management)
5. [Node Definitions](#node-definitions)
6. [Workflow Graphs](#workflow-graphs)
7. [Integration with Existing Components](#integration-with-existing-components)
8. [Advanced Features](#advanced-features)
9. [Implementation Structure](#implementation-structure)

---

## What is LangGraph?

LangGraph is a library for building **stateful, multi-actor applications** with LLMs. It provides:

- **Graph-based workflows**: Model complex processes as directed graphs
- **State management**: Maintain context across multiple steps
- **Conditional routing**: Make decisions based on intermediate results
- **Human-in-the-loop**: Support for user feedback and approval
- **Error handling**: Built-in retry and recovery mechanisms
- **Parallel processing**: Execute multiple nodes simultaneously
- **Persistence**: Save and resume workflow state

---

## Why LangGraph for RAGSQL?

### Current Limitations (Without LangGraph)
- **Linear pipeline**: Fixed sequence of steps
- **No state management**: Each query is independent
- **Limited error recovery**: Failures require manual intervention
- **No conversation context**: Can't build on previous queries
- **Single execution path**: No conditional logic
- **No refinement loops**: Can't iteratively improve SQL

### Benefits with LangGraph
- **Multi-step workflows**: Complex queries broken into steps
- **Conversation memory**: Maintain context across chat turns
- **Conditional routing**: Different paths for different query types
- **Self-correction**: Automatic refinement on validation failures
- **Parallel retrieval**: Search multiple schema versions simultaneously
- **Human approval**: Optional human review for critical queries
- **Audit trail**: Track all decisions and state changes

---

## LangGraph Architecture Overview

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend Chatbot                          │
│              (React/Next.js with WebSocket)                   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        │ User Query + Context
                        ↓
┌─────────────────────────────────────────────────────────────┐
│              LangGraph Workflow Orchestrator                 │
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              State (Persistent)                      │   │
│  │  - user_query                                        │   │
│  │  - conversation_history                              │   │
│  │  - retrieved_schemas                                  │   │
│  │  - generated_sql                                     │   │
│  │  - validation_results                               │   │
│  │  - execution_results                                 │   │
│  │  - error_history                                     │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │  Node 1  │→ │  Node 2  │→ │  Node 3  │→ │  Node 4  │  │
│  │ Classify │  │ Retrieve │  │ Generate │  │ Validate │  │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  │
│       │              │              │              │         │
│       └──────────────┴──────────────┴──────────────┘         │
│                        │                                       │
│                   Conditional                                  │
│                    Routing                                     │
└─────────────────────────┬─────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│              Existing RAGSQL Components                      │
│  - Retriever (with PGVector)                                 │
│  - SQLGenerator (OpenAI)                                     │
│  - SQLValidator                                             │
│  - VectorStore (PostgreSQL)                                  │
│  - OpenCLIP (for images)                                     │
└─────────────────────────────────────────────────────────────┘
```

---

## State Management

### State Schema

```python
from typing import TypedDict, List, Optional, Dict, Any
from langgraph.graph import StateGraph

class RAGSQLState(TypedDict):
    """State maintained throughout the LangGraph workflow."""
    
    # User Input
    user_query: str
    query_type: Optional[str]  # "text", "image", "multimodal"
    image_data: Optional[bytes]
    session_id: str
    
    # Schema Retrieval
    schema_version: Optional[str]
    retrieved_chunks: List[Dict[str, Any]]
    schema_context: Optional[str]
    retrieval_metadata: Dict[str, Any]
    
    # SQL Generation
    generated_sql: Optional[str]
    generation_attempts: int
    generation_metadata: Dict[str, Any]
    
    # Validation
    validation_result: Optional[Dict[str, Any]]
    is_valid: bool
    validation_errors: List[str]
    validation_warnings: List[str]
    
    # Execution (optional)
    execution_result: Optional[Dict[str, Any]]
    execution_error: Optional[str]
    
    # Conversation Context
    conversation_history: List[Dict[str, str]]
    previous_queries: List[str]
    previous_sql: List[str]
    
    # Error Handling
    error_count: int
    error_history: List[Dict[str, Any]]
    needs_human_review: bool
    
    # Routing Decisions
    next_node: Optional[str]
    should_retry: bool
    should_refine: bool
```

### State Persistence

LangGraph supports checkpointing state to:
- **Memory**: In-memory (development)
- **PostgreSQL**: Persistent storage (production)
- **Redis**: Fast key-value store
- **File system**: Local development

---

## Node Definitions

### Node 1: Classify Query

**Purpose**: Determine query type and routing strategy

```python
def classify_query_node(state: RAGSQLState) -> RAGSQLState:
    """Classify the user query to determine processing path."""
    
    query = state["user_query"]
    has_image = state.get("image_data") is not None
    
    # Use LLM to classify query
    classification = classify_with_llm(query, has_image)
    
    # Determine query type
    if has_image:
        query_type = "multimodal"
    elif classification.is_schema_question:
        query_type = "schema_inquiry"
    elif classification.is_complex:
        query_type = "complex"
    else:
        query_type = "simple"
    
    # Update state
    state["query_type"] = query_type
    state["next_node"] = "retrieve_schema"
    
    return state
```

**Routing Logic**:
- Simple query → Direct to generation
- Complex query → Enhanced retrieval
- Schema inquiry → Schema explanation node
- Multimodal → OpenCLIP processing

---

### Node 2: Retrieve Schema

**Purpose**: Retrieve relevant schema information

```python
def retrieve_schema_node(state: RAGSQLState) -> RAGSQLState:
    """Retrieve relevant schema chunks from vector store."""
    
    query = state["user_query"]
    query_type = state["query_type"]
    version = state.get("schema_version")
    
    # Use existing Retriever
    retriever = Retriever()
    
    if query_type == "multimodal":
        # Multi-modal retrieval with OpenCLIP
        chunks = retriever.retrieve_multimodal(
            query=query,
            image=state.get("image_data"),
            version=version
        )
    else:
        # Standard text retrieval
        chunks = retriever.retrieve(query, version=version)
    
    # Format context
    context = retriever.format_context(chunks)
    
    # Update state
    state["retrieved_chunks"] = chunks
    state["schema_context"] = context
    state["retrieval_metadata"] = {
        "chunk_count": len(chunks),
        "version": version or "latest"
    }
    state["next_node"] = "generate_sql"
    
    return state
```

**Parallel Retrieval** (Advanced):
- Search multiple schema versions simultaneously
- Combine results based on relevance
- Handle version conflicts

---

### Node 3: Generate SQL

**Purpose**: Generate SQL query using LLM

```python
def generate_sql_node(state: RAGSQLState) -> RAGSQLState:
    """Generate SQL query from natural language."""
    
    query = state["user_query"]
    context = state["schema_context"]
    conversation_history = state.get("conversation_history", [])
    
    # Use existing SQLGenerator
    generator = SQLGenerator()
    
    # Include conversation history for context
    enhanced_prompt = build_prompt_with_history(
        query, context, conversation_history
    )
    
    # Generate SQL
    result = generator.generate(
        user_query=query,
        schema_context=context,
        conversation_context=conversation_history
    )
    
    # Update state
    state["generated_sql"] = result["sql"]
    state["generation_metadata"] = result["metadata"]
    state["generation_attempts"] = state.get("generation_attempts", 0) + 1
    state["next_node"] = "validate_sql"
    
    return state
```

**Error Handling**:
- If generation fails → Route to error recovery node
- If SQL is empty → Route to refinement node

---

### Node 4: Validate SQL

**Purpose**: Validate generated SQL

```python
def validate_sql_node(state: RAGSQLState) -> RAGSQLState:
    """Validate the generated SQL query."""
    
    sql = state["generated_sql"]
    version = state.get("schema_version")
    
    # Use existing SQLValidator
    validator = SQLValidator()
    validation = validator.validate(sql, version=version)
    
    # Update state
    state["validation_result"] = validation
    state["is_valid"] = validation["valid"]
    state["validation_errors"] = validation.get("errors", [])
    state["validation_warnings"] = validation.get("warnings", [])
    
    # Conditional routing
    if validation["valid"]:
        state["next_node"] = "check_human_review"
    else:
        state["next_node"] = "refine_sql"  # Route to refinement
        state["should_refine"] = True
    
    return state
```

**Routing Decisions**:
- Valid SQL → Continue to execution or return
- Invalid SQL → Route to refinement
- Warnings only → Optional human review

---

### Node 5: Refine SQL (New)

**Purpose**: Improve SQL based on validation errors

```python
def refine_sql_node(state: RAGSQLState) -> RAGSQLState:
    """Refine SQL query based on validation errors."""
    
    sql = state["generated_sql"]
    errors = state["validation_errors"]
    context = state["schema_context"]
    
    # Use LLM to refine SQL
    refinement_prompt = f"""
    The following SQL query has errors:
    {sql}
    
    Errors: {errors}
    
    Schema context: {context}
    
    Please provide a corrected SQL query.
    """
    
    generator = SQLGenerator()
    refined_result = generator.generate(
        user_query=refinement_prompt,
        schema_context=context
    )
    
    # Update state
    state["generated_sql"] = refined_result["sql"]
    state["generation_attempts"] += 1
    state["next_node"] = "validate_sql"  # Re-validate
    
    # Prevent infinite loops
    if state["generation_attempts"] > 3:
        state["next_node"] = "human_review"
        state["needs_human_review"] = True
    
    return state
```

**Loop Prevention**:
- Maximum refinement attempts (e.g., 3)
- Escalate to human review after max attempts

---

### Node 6: Check Human Review

**Purpose**: Determine if human review is needed

```python
def check_human_review_node(state: RAGSQLState) -> RAGSQLState:
    """Check if query requires human review."""
    
    sql = state["generated_sql"]
    query_type = state["query_type"]
    warnings = state.get("validation_warnings", [])
    
    # Criteria for human review
    needs_review = (
        query_type == "complex" or
        "DELETE" in sql.upper() or
        "DROP" in sql.upper() or
        "UPDATE" in sql.upper() or
        len(warnings) > 2 or
        state.get("error_count", 0) > 0
    )
    
    state["needs_human_review"] = needs_review
    
    if needs_review:
        state["next_node"] = "human_review"
    else:
        state["next_node"] = "format_response"
    
    return state
```

---

### Node 7: Human Review (Optional)

**Purpose**: Wait for human approval

```python
def human_review_node(state: RAGSQLState) -> RAGSQLState:
    """Wait for human approval of SQL query."""
    
    # In a real implementation, this would:
    # 1. Send SQL to frontend for review
    # 2. Wait for user approval/rejection
    # 3. Update state based on response
    
    # For now, auto-approve (can be configured)
    if state.get("auto_approve", False):
        state["next_node"] = "format_response"
    else:
        # Wait for human input (would use checkpointing)
        state["next_node"] = "wait_for_approval"
    
    return state
```

---

### Node 8: Format Response

**Purpose**: Prepare final response

```python
def format_response_node(state: RAGSQLState) -> RAGSQLState:
    """Format the final response for the user."""
    
    response = {
        "sql": state["generated_sql"],
        "context": state["schema_context"],
        "validation": state["validation_result"],
        "metadata": {
            "version": state.get("schema_version"),
            "chunks_retrieved": len(state.get("retrieved_chunks", [])),
            "generation_attempts": state.get("generation_attempts", 1),
            "query_type": state.get("query_type")
        }
    }
    
    # Update conversation history
    state["conversation_history"].append({
        "role": "user",
        "content": state["user_query"]
    })
    state["conversation_history"].append({
        "role": "assistant",
        "content": state["generated_sql"]
    })
    
    state["response"] = response
    state["next_node"] = "end"
    
    return state
```

---

## Workflow Graphs

### Graph 1: Simple Query Workflow

```
START
  ↓
[Classify Query] → Simple
  ↓
[Retrieve Schema]
  ↓
[Generate SQL]
  ↓
[Validate SQL] → Valid
  ↓
[Format Response]
  ↓
END
```

### Graph 2: Complex Query with Refinement

```
START
  ↓
[Classify Query] → Complex
  ↓
[Retrieve Schema] (Enhanced)
  ↓
[Generate SQL]
  ↓
[Validate SQL] → Invalid
  ↓
[Refine SQL]
  ↓
[Validate SQL] → Valid
  ↓
[Check Human Review] → Not Needed
  ↓
[Format Response]
  ↓
END
```

### Graph 3: Multi-Modal Query

```
START
  ↓
[Classify Query] → Multimodal
  ↓
[Process Image] (OpenCLIP)
  ↓
[Retrieve Schema] (Multi-modal)
  ↓
[Generate SQL]
  ↓
[Validate SQL]
  ↓
[Format Response]
  ↓
END
```

### Graph 4: Error Recovery Workflow

```
[Generate SQL] → Error
  ↓
[Error Recovery Node]
  ↓
[Log Error]
  ↓
[Retry?] → Yes (max 3 attempts)
  ↓
[Generate SQL] (with error context)
  ↓
[Validate SQL]
  ↓
[Format Response]
```

---

## Integration with Existing Components

### 1. Retriever Integration

```python
# Existing: rag/retrieve.py
class Retriever:
    def retrieve(self, query, version=None):
        # Existing implementation
        pass

# LangGraph Node uses existing Retriever
def retrieve_schema_node(state):
    retriever = Retriever()  # Use existing class
    chunks = retriever.retrieve(state["user_query"])
    # ... update state
```

### 2. SQLGenerator Integration

```python
# Existing: rag/generate.py
class SQLGenerator:
    def generate(self, query, context):
        # Existing implementation
        pass

# LangGraph Node uses existing Generator
def generate_sql_node(state):
    generator = SQLGenerator()  # Use existing class
    result = generator.generate(...)
    # ... update state
```

### 3. SQLValidator Integration

```python
# Existing: rag/validate.py
class SQLValidator:
    def validate(self, sql, version=None):
        # Existing implementation
        pass

# LangGraph Node uses existing Validator
def validate_sql_node(state):
    validator = SQLValidator()  # Use existing class
    result = validator.validate(...)
    # ... update state
```

### 4. VectorStore Integration

LangGraph can work with LangChain's PGVector integration:

```python
from langchain_community.vectorstores import PGVector
from langchain_openai import OpenAIEmbeddings

# Use LangChain's PGVector (compatible with existing pgvector)
vector_store = PGVector(
    connection_string=postgres_connection,
    embedding_function=OpenAIEmbeddings(),
    collection_name="schema_chunks"
)

# Use in LangGraph retrieval node
def retrieve_with_langchain(state):
    docs = vector_store.similarity_search(
        state["user_query"],
        k=5,
        filter={"version": state.get("schema_version")}
    )
    # ... process results
```

---

## Advanced Features

### 1. Parallel Schema Retrieval

```python
def parallel_retrieve_node(state: RAGSQLState) -> RAGSQLState:
    """Retrieve from multiple schema versions in parallel."""
    
    versions = ["1.0.0", "1.1.0", "latest"]
    retriever = Retriever()
    
    # Parallel retrieval (LangGraph supports this)
    results = []
    for version in versions:
        chunks = retriever.retrieve(
            state["user_query"],
            version=version
        )
        results.append({
            "version": version,
            "chunks": chunks,
            "relevance_score": calculate_relevance(chunks)
        })
    
    # Select best version or combine
    best_result = max(results, key=lambda x: x["relevance_score"])
    state["retrieved_chunks"] = best_result["chunks"]
    state["schema_version"] = best_result["version"]
    
    return state
```

### 2. Conversation Memory

```python
def build_conversation_context(state: RAGSQLState) -> str:
    """Build context from conversation history."""
    
    history = state.get("conversation_history", [])
    context_parts = []
    
    # Include recent conversation
    for msg in history[-5:]:  # Last 5 messages
        context_parts.append(f"{msg['role']}: {msg['content']}")
    
    # Include previous SQL queries
    previous_sql = state.get("previous_sql", [])
    if previous_sql:
        context_parts.append("Previous SQL queries:")
        for sql in previous_sql[-3:]:  # Last 3 SQL queries
            context_parts.append(f"  - {sql}")
    
    return "\n".join(context_parts)
```

### 3. Conditional Routing Based on Query Complexity

```python
def route_by_complexity(state: RAGSQLState) -> str:
    """Route to different paths based on query complexity."""
    
    query = state["user_query"]
    complexity = analyze_complexity(query)
    
    if complexity == "simple":
        return "simple_generation_path"
    elif complexity == "medium":
        return "enhanced_retrieval_path"
    else:
        return "complex_workflow_path"
```

### 4. Self-Correction Loop

```python
# LangGraph supports cycles for self-correction
graph.add_edge("validate_sql", "refine_sql")  # If invalid
graph.add_edge("refine_sql", "validate_sql")  # Re-validate
graph.add_conditional_edges(
    "validate_sql",
    should_continue_loop,  # Check if should retry
    {
        "continue": "refine_sql",
        "stop": "format_response"
    }
)
```

### 5. Human-in-the-Loop

```python
def human_feedback_node(state: RAGSQLState) -> RAGSQLState:
    """Get human feedback and update SQL."""
    
    # Send to frontend for review
    feedback_request = {
        "sql": state["generated_sql"],
        "validation": state["validation_result"],
        "session_id": state["session_id"]
    }
    
    # Wait for feedback (using checkpointing)
    # In production, this would use a message queue or WebSocket
    
    feedback = get_human_feedback(state["session_id"])
    
    if feedback["approved"]:
        state["next_node"] = "format_response"
    elif feedback["suggestions"]:
        state["refinement_instructions"] = feedback["suggestions"]
        state["next_node"] = "refine_sql"
    else:
        state["next_node"] = "end"  # User rejected
    
    return state
```

---

## Implementation Structure

### File Structure

```
RAGSQL/
├── langgraph/
│   ├── __init__.py
│   ├── graph.py              # Main graph definition
│   ├── state.py              # State schema
│   ├── nodes/
│   │   ├── __init__.py
│   │   ├── classify.py       # Query classification
│   │   ├── retrieve.py      # Schema retrieval
│   │   ├── generate.py      # SQL generation
│   │   ├── validate.py       # SQL validation
│   │   ├── refine.py         # SQL refinement
│   │   ├── review.py         # Human review
│   │   └── format.py         # Response formatting
│   ├── edges.py              # Conditional routing logic
│   └── checkpoint.py         # State persistence
│
├── api/
│   ├── routes/
│   │   └── langgraph.py      # LangGraph API endpoints
│   └── services/
│       └── graph_service.py  # Graph execution service
│
└── main.py                   # MODIFY: Add LangGraph option
```

### Graph Definition Example

```python
# langgraph/graph.py
from langgraph.graph import StateGraph, END
from langgraph.checkpoint import MemorySaver
from .state import RAGSQLState
from .nodes import (
    classify_query_node,
    retrieve_schema_node,
    generate_sql_node,
    validate_sql_node,
    refine_sql_node,
    check_human_review_node,
    format_response_node
)

def create_ragsql_graph():
    """Create the RAGSQL LangGraph workflow."""
    
    # Create graph
    workflow = StateGraph(RAGSQLState)
    
    # Add nodes
    workflow.add_node("classify", classify_query_node)
    workflow.add_node("retrieve", retrieve_schema_node)
    workflow.add_node("generate", generate_sql_node)
    workflow.add_node("validate", validate_sql_node)
    workflow.add_node("refine", refine_sql_node)
    workflow.add_node("check_review", check_human_review_node)
    workflow.add_node("format", format_response_node)
    
    # Define edges
    workflow.set_entry_point("classify")
    
    workflow.add_edge("classify", "retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", "validate")
    
    # Conditional edges
    workflow.add_conditional_edges(
        "validate",
        route_by_validation_result,
        {
            "valid": "check_review",
            "invalid": "refine",
            "error": "format"  # Return with error
        }
    )
    
    workflow.add_edge("refine", "validate")  # Loop back
    workflow.add_conditional_edges(
        "check_review",
        route_by_review_need,
        {
            "review": "human_review",  # Would need human_review node
            "continue": "format"
        }
    )
    
    workflow.add_edge("format", END)
    
    # Add checkpointing
    memory = MemorySaver()  # Or PostgreSQL checkpoint
    app = workflow.compile(checkpointer=memory)
    
    return app
```

### API Integration

```python
# api/routes/langgraph.py
from fastapi import APIRouter
from langgraph.graph import StateGraph
from langgraph.checkpoint import PostgresSaver
from langgraph.graph import create_ragsql_graph

router = APIRouter()
graph_app = create_ragsql_graph()

@router.post("/api/langgraph/query")
async def query_with_langgraph(request: QueryRequest):
    """Execute query using LangGraph workflow."""
    
    # Initialize state
    initial_state = {
        "user_query": request.message,
        "session_id": request.session_id or str(uuid.uuid4()),
        "conversation_history": [],
        "generation_attempts": 0,
        "error_count": 0
    }
    
    # Execute graph
    config = {"configurable": {"thread_id": request.session_id}}
    result = graph_app.invoke(initial_state, config)
    
    return {
        "sql": result["generated_sql"],
        "validation": result["validation_result"],
        "metadata": result.get("metadata", {})
    }

@router.websocket("/api/langgraph/stream")
async def stream_langgraph(websocket: WebSocket):
    """Stream LangGraph execution steps."""
    
    await websocket.accept()
    
    # Create stream
    config = {"configurable": {"thread_id": session_id}}
    
    async for event in graph_app.astream(initial_state, config):
        # Send each node's output
        for node_name, node_output in event.items():
            await websocket.send_json({
                "node": node_name,
                "state": node_output,
                "timestamp": datetime.now().isoformat()
            })
```

---

## Benefits Summary

### 1. **Stateful Workflows**
- Maintain conversation context
- Track intermediate results
- Support multi-turn conversations

### 2. **Conditional Routing**
- Different paths for different query types
- Error recovery and retry logic
- Human-in-the-loop support

### 3. **Error Handling**
- Automatic refinement loops
- Error recovery nodes
- Fallback strategies

### 4. **Observability**
- Track all state changes
- Audit trail of decisions
- Debug workflow execution

### 5. **Scalability**
- Parallel node execution
- Checkpointing for long-running workflows
- Resume from saved state

### 6. **Extensibility**
- Easy to add new nodes
- Modular architecture
- Reusable components

---

## Migration Path

### Phase 1: Basic Graph
- Implement simple linear workflow
- Use existing RAGSQL components
- Add state management

### Phase 2: Conditional Routing
- Add query classification
- Implement refinement loop
- Add error handling

### Phase 3: Advanced Features
- Human-in-the-loop
- Parallel retrieval
- Conversation memory

### Phase 4: Production
- PostgreSQL checkpointing
- Monitoring and logging
- Performance optimization

---

This architecture enhances RAGSQL with LangGraph's powerful workflow capabilities while maintaining compatibility with existing components.

