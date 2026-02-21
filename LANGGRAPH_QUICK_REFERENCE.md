# LangGraph Quick Reference for RAGSQL

## 🎯 Key Concepts

### What LangGraph Adds
- **Stateful workflows**: Maintain context across steps
- **Conditional routing**: Different paths based on results
- **Error recovery**: Automatic retry and refinement
- **Human-in-the-loop**: Optional approval steps
- **Parallel execution**: Run multiple nodes simultaneously

---

## 📊 Workflow Comparison

### Before (Linear Pipeline)
```
Query → Retrieve → Generate → Validate → Return
```
- No state management
- No error recovery
- No conversation context
- Fixed execution path

### After (LangGraph)
```
Query → [Classify] → [Retrieve] → [Generate] → [Validate]
                                    ↓ Invalid
                              [Refine] → [Validate] → [Format] → Return
```
- Stateful execution
- Conditional routing
- Self-correction loops
- Conversation memory

---

## 🔄 Core Workflow Nodes

### 1. Classify Query
- **Input**: User query
- **Output**: Query type (simple/complex/multimodal)
- **Routing**: Different paths based on type

### 2. Retrieve Schema
- **Input**: Query + type
- **Output**: Relevant schema chunks
- **Enhancement**: Parallel retrieval from multiple versions

### 3. Generate SQL
- **Input**: Query + schema context + conversation history
- **Output**: Generated SQL
- **Enhancement**: Context-aware generation

### 4. Validate SQL
- **Input**: Generated SQL
- **Output**: Validation result
- **Routing**: Valid → Continue, Invalid → Refine

### 5. Refine SQL (New)
- **Input**: SQL + validation errors
- **Output**: Improved SQL
- **Loop**: Back to validation (max 3 attempts)

### 6. Check Human Review
- **Input**: SQL + metadata
- **Output**: Review decision
- **Routing**: Needs review → Human node, Else → Format

### 7. Format Response
- **Input**: All state
- **Output**: Final response
- **Side effect**: Update conversation history

---

## 📁 State Schema

```python
class RAGSQLState:
    # Input
    user_query: str
    query_type: str
    session_id: str
    
    # Retrieval
    retrieved_chunks: List[Dict]
    schema_context: str
    
    # Generation
    generated_sql: str
    generation_attempts: int
    
    # Validation
    validation_result: Dict
    is_valid: bool
    
    # Conversation
    conversation_history: List[Dict]
    
    # Routing
    next_node: str
    should_refine: bool
```

---

## 🔀 Conditional Routing Examples

### Route by Validation Result
```python
def route_by_validation(state):
    if state["is_valid"]:
        return "format_response"
    elif state["generation_attempts"] < 3:
        return "refine_sql"
    else:
        return "human_review"
```

### Route by Query Type
```python
def route_by_type(state):
    if state["query_type"] == "multimodal":
        return "process_image"
    elif state["query_type"] == "complex":
        return "enhanced_retrieve"
    else:
        return "standard_retrieve"
```

---

## 🔄 Self-Correction Loop

```
[Generate SQL] → [Validate] → Invalid
                              ↓
                        [Refine SQL]
                              ↓
                        [Validate] → Invalid (attempt 2)
                              ↓
                        [Refine SQL]
                              ↓
                        [Validate] → Valid ✓
                              ↓
                        [Format Response]
```

**Loop Prevention**:
- Max 3 refinement attempts
- Escalate to human review after max

---

## 🗄️ State Persistence

### Options
1. **Memory** (Development)
   ```python
   from langgraph.checkpoint import MemorySaver
   checkpointer = MemorySaver()
   ```

2. **PostgreSQL** (Production)
   ```python
   from langgraph.checkpoint import PostgresSaver
   checkpointer = PostgresSaver(connection_string)
   ```

3. **Redis** (Fast)
   ```python
   from langgraph.checkpoint import RedisSaver
   checkpointer = RedisSaver(redis_url)
   ```

### Benefits
- Resume interrupted workflows
- Maintain conversation state
- Audit trail
- Debugging

---

## 🔌 Integration Points

### Existing Components
- ✅ `Retriever` → Used in retrieve node
- ✅ `SQLGenerator` → Used in generate node
- ✅ `SQLValidator` → Used in validate node
- ✅ `VectorStore` → Used in retrieve node

### New Components
- 🆕 `ClassifyNode` → Query classification
- 🆕 `RefineNode` → SQL refinement
- 🆕 `ReviewNode` → Human review
- 🆕 `GraphOrchestrator` → Workflow management

---

## 📊 Graph Definition

```python
# Create graph
workflow = StateGraph(RAGSQLState)

# Add nodes
workflow.add_node("classify", classify_node)
workflow.add_node("retrieve", retrieve_node)
workflow.add_node("generate", generate_node)
workflow.add_node("validate", validate_node)
workflow.add_node("refine", refine_node)
workflow.add_node("format", format_node)

# Set entry point
workflow.set_entry_point("classify")

# Add edges
workflow.add_edge("classify", "retrieve")
workflow.add_edge("retrieve", "generate")
workflow.add_edge("generate", "validate")

# Conditional edges
workflow.add_conditional_edges(
    "validate",
    route_function,
    {"valid": "format", "invalid": "refine"}
)

workflow.add_edge("refine", "validate")  # Loop

# Compile
app = workflow.compile(checkpointer=checkpointer)
```

---

## 🚀 Usage Examples

### Basic Execution
```python
# Initialize state
state = {
    "user_query": "How many customers?",
    "session_id": "abc123"
}

# Execute
result = app.invoke(state, config={"thread_id": "abc123"})
print(result["generated_sql"])
```

### Streaming Execution
```python
# Stream node outputs
for event in app.stream(state, config={"thread_id": "abc123"}):
    for node, output in event.items():
        print(f"{node}: {output}")
```

### Resume from Checkpoint
```python
# Resume previous workflow
result = app.invoke(
    state,
    config={
        "thread_id": "abc123",
        "configurable": {"recursion_limit": 50}
    }
)
```

---

## 🎨 Advanced Features

### 1. Parallel Retrieval
```python
# Retrieve from multiple versions simultaneously
versions = ["1.0.0", "1.1.0", "latest"]
results = parallel_retrieve(query, versions)
best = select_best(results)
```

### 2. Conversation Memory
```python
# Include previous queries in context
context = build_context(
    current_query=query,
    history=conversation_history[-5:],
    previous_sql=previous_sql[-3:]
)
```

### 3. Human Feedback Loop
```python
# Wait for human approval
if needs_review(sql):
    feedback = await get_human_feedback(session_id)
    if feedback["approved"]:
        return sql
    else:
        refine_with_feedback(sql, feedback)
```

---

## 📦 Dependencies

```txt
langgraph>=0.2.0
langchain>=0.3.0
langchain-openai>=0.2.0
langchain-community>=0.3.0
```

---

## 🔍 Monitoring & Debugging

### State Inspection
```python
# Get current state
current_state = app.get_state(config={"thread_id": "abc123"})
print(current_state.values)
```

### Execution Trace
```python
# Trace execution path
for step in app.get_state_history(config={"thread_id": "abc123"}):
    print(f"{step.node}: {step.output}")
```

---

## 🎯 Benefits Summary

| Feature | Without LangGraph | With LangGraph |
|---------|------------------|----------------|
| State Management | ❌ None | ✅ Full state tracking |
| Error Recovery | ❌ Manual | ✅ Automatic retry |
| Conversation | ❌ Stateless | ✅ Context-aware |
| Routing | ❌ Linear | ✅ Conditional |
| Human Review | ❌ Not supported | ✅ Built-in |
| Parallel Execution | ❌ Sequential | ✅ Parallel nodes |
| Observability | ❌ Limited | ✅ Full trace |

---

## 🚦 Implementation Phases

### Phase 1: Basic Graph
- Linear workflow with state
- Use existing components
- Basic error handling

### Phase 2: Conditional Routing
- Query classification
- Validation-based routing
- Refinement loop

### Phase 3: Advanced Features
- Human-in-the-loop
- Parallel retrieval
- Conversation memory

### Phase 4: Production
- PostgreSQL checkpointing
- Monitoring
- Performance optimization

---

For detailed architecture, see `LANGGRAPH_ARCHITECTURE.md`

