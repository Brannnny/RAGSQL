# LangGraph Workflow Diagrams for RAGSQL

Visual representations of how LangGraph workflows enhance the RAGSQL system.

## 1. Simple Query Workflow

```
┌─────────────────────────────────────────────────────────┐
│                    User Query                            │
│           "How many customers do we have?"              │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Classify Query]     │
         │   Type: Simple         │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Retrieve Schema]     │
         │  - Embed query         │
         │  - Search vector store │
         │  - Get top 5 chunks    │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Generate SQL]     │
         │   - Build prompt      │
         │   - Call OpenAI LLM   │
         │   - Extract SQL       │
         └───────────┬──────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Validate SQL]      │
         │   ✓ Valid             │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Format Response]    │
         │  - SQL query           │
         │  - Validation result   │
         │  - Metadata            │
         └───────────┬───────────┘
                     │
                     ▼
              Return to User
```

---

## 2. Complex Query with Refinement Loop

```
┌─────────────────────────────────────────────────────────┐
│              Complex Query                               │
│  "Show me customers who ordered more than 5 items       │
│   in the last month, grouped by region"                 │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Classify Query]     │
         │   Type: Complex        │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Retrieve Schema]     │
         │  (Enhanced retrieval)  │
         │  - More chunks (top 10)│
         │  - Multiple tables     │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Generate SQL]       │
         │   Attempt 1             │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Validate SQL]       │
         │   ✗ Invalid            │
         │   Errors:              │
         │   - Missing JOIN       │
         │   - Wrong column name   │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Refine SQL]         │
         │   - Include errors     │
         │   - Regenerate         │
         │   Attempt 2             │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Validate SQL]       │
         │   ✓ Valid              │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Check Human Review]  │
         │   Needs review: No      │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Format Response]     │
         └───────────┬───────────┘
                     │
                     ▼
              Return to User
```

---

## 3. Multi-Modal Query Workflow

```
┌─────────────────────────────────────────────────────────┐
│              Multi-Modal Query                           │
│  Text: "Show customers from this diagram"              │
│  Image: [Database ER Diagram]                          │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Classify Query]     │
         │   Type: Multimodal     │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Process Image]        │
         │  - OpenCLIP encode     │
         │  - Extract schema info │
         │  - Generate embeddings │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Retrieve Schema]     │
         │  (Multi-modal search)   │
         │  - Text embedding      │
         │  - Image embedding     │
         │  - Combined search      │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Generate SQL]       │
         │   (With visual context)│
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Validate SQL]       │
         │   ✓ Valid              │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Format Response]     │
         └───────────┬───────────┘
                     │
                     ▼
              Return to User
```

---

## 4. Error Recovery Workflow

```
┌─────────────────────────────────────────────────────────┐
│                    User Query                            │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Generate SQL]       │
         │   Attempt 1             │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Validate SQL]       │
         │   ✗ Error:              │
         │   - Syntax error        │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Error Recovery]       │
         │  - Log error             │
         │  - Check retry count     │
         │  - Attempts: 1/3          │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Refine SQL]         │
         │   - Fix syntax          │
         │   Attempt 2             │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Validate SQL]       │
         │   ✗ Error:              │
         │   - Schema mismatch      │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Error Recovery]       │
         │  - Log error             │
         │  - Attempts: 2/3         │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Refine SQL]         │
         │   - Fix schema refs     │
         │   Attempt 3             │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Validate SQL]       │
         │   ✓ Valid              │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Format Response]     │
         │  (with error history)   │
         └───────────┬───────────┘
                     │
                     ▼
              Return to User
```

---

## 5. Human-in-the-Loop Workflow

```
┌─────────────────────────────────────────────────────────┐
│              Critical Query                             │
│  "Delete all customers from region X"                   │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Generate SQL]       │
         │   DELETE statement      │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Validate SQL]       │
         │   ✓ Valid (syntax)      │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Check Human Review]  │
         │   Needs review: Yes     │
         │   Reason: DELETE op     │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Human Review Node]   │
         │  - Send to frontend     │
         │  - Wait for approval    │
         │  - State: Pending       │
         └───────────┬───────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
         ▼                       ▼
    [Approved]            [Rejected]
         │                       │
         │                       └───► [Format Response]
         │                                 (Rejected)
         │
         ▼
         ┌───────────────────────┐
         │  [Format Response]     │
         │  - SQL query           │
         │  - Approved by user    │
         └───────────┬───────────┘
                     │
                     ▼
              Return to User
```

---

## 6. Parallel Schema Retrieval

```
┌─────────────────────────────────────────────────────────┐
│                    User Query                            │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Classify Query]     │
         │   Type: Complex        │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────────────────────┐
         │     [Parallel Retrieve Schema]        │
         │                                        │
         │  ┌──────────┐  ┌──────────┐  ┌──────────┐│
         │  │ Version  │  │ Version │  │ Version ││
         │  │  1.0.0   │  │  1.1.0  │  │  latest ││
         │  └────┬─────┘  └────┬────┘  └────┬────┘│
         │       │              │             │     │
         │       └──────┬───────┴──────┬──────┘     │
         │              │               │            │
         │              ▼               ▼            │
         │      [Vector Search]  [Vector Search]      │
         │              │               │            │
         │              └───────┬───────┘            │
         │                      │                    │
         │                      ▼                    │
         │            [Combine Results]              │
         │            - Select best version          │
         │            - Merge relevant chunks        │
         └──────────────────────┬────────────────────┘
                                │
                                ▼
                     Continue to Generate
```

---

## 7. Conversation-Aware Workflow

```
┌─────────────────────────────────────────────────────────┐
│              Conversation Turn 1                         │
│  User: "How many customers?"                            │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Generate SQL]     │
         │   SELECT COUNT(*)      │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Update History]     │
         │  - Save query           │
         │  - Save SQL             │
         └───────────┬───────────┘
                     │
                     ▼
              Return Response
                     │
                     │
┌─────────────────────────────────────────────────────────┐
│              Conversation Turn 2                         │
│  User: "What about orders?"                             │
│  (Context: Previous query about customers)              │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Load Conversation]    │
         │  - Previous queries     │
         │  - Previous SQL         │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Generate SQL]        │
         │   (With context)         │
         │   - Understand "orders" │
         │   - Reference customers │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Update History]      │
         │  - Append to history    │
         └───────────┬───────────┘
                     │
                     ▼
              Return Response
```

---

## 8. Complete Graph Structure

```
                    START
                     │
                     ▼
         ┌───────────────────────┐
         │   [Classify Query]     │
         └───────────┬───────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
    [Simple]              [Complex/Multimodal]
         │                       │
         │                       ▼
         │              ┌───────────────────────┐
         │              │  [Process Image]      │
         │              │  (if multimodal)       │
         │              └───────────┬───────────┘
         │                         │
         └───────────┬──────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Retrieve Schema]      │
         │  (Standard or Enhanced)  │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Generate SQL]       │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   [Validate SQL]      │
         └───────────┬───────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
    [Valid]                [Invalid]
         │                       │
         │                       ▼
         │              ┌───────────────────────┐
         │              │   [Refine SQL]        │
         │              │   (Loop back)          │
         │              └───────────┬───────────┘
         │                         │
         │                         │ (Max 3 attempts)
         │                         │
         └───────────┬──────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  [Check Human Review]  │
         └───────────┬───────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
   [Needs Review]        [No Review]
         │                       │
         │                       ▼
         │              ┌───────────────────────┐
         │              │  [Format Response]     │
         │              └───────────┬───────────┘
         │                         │
         ▼                         │
┌───────────────────────┐         │
│  [Human Review]        │         │
│  - Wait for approval    │         │
└───────────┬───────────┘         │
            │                     │
    ┌───────┴───────┐             │
    │               │             │
[Approved]    [Rejected]          │
    │               │             │
    └───────┬───────┘             │
            │                     │
            └───────────┬─────────┘
                        │
                        ▼
                    END
```

---

## 9. State Flow Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    Initial State                        │
│  {                                                     │
│    user_query: "How many customers?",                  │
│    session_id: "abc123",                              │
│    conversation_history: [],                           │
│    generation_attempts: 0                              │
│  }                                                     │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼ [Classify]
┌─────────────────────────────────────────────────────────┐
│                    After Classify                       │
│  {                                                     │
│    query_type: "simple",                               │
│    next_node: "retrieve"                               │
│  }                                                     │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼ [Retrieve]
┌─────────────────────────────────────────────────────────┐
│                    After Retrieve                       │
│  {                                                     │
│    retrieved_chunks: [...],                            │
│    schema_context: "Table: customers...",               │
│    schema_version: "1.0.0"                             │
│  }                                                     │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼ [Generate]
┌─────────────────────────────────────────────────────────┐
│                    After Generate                       │
│  {                                                     │
│    generated_sql: "SELECT COUNT(*) FROM customers;",  │
│    generation_attempts: 1                              │
│  }                                                     │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼ [Validate]
┌─────────────────────────────────────────────────────────┐
│                    After Validate                        │
│  {                                                     │
│    is_valid: true,                                     │
│    validation_result: {...},                           │
│    validation_errors: []                               │
│  }                                                     │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼ [Format]
┌─────────────────────────────────────────────────────────┐
│                    Final State                          │
│  {                                                     │
│    response: {                                         │
│      sql: "SELECT COUNT(*) FROM customers;",          │
│      validation: {...},                                │
│      metadata: {...}                                    │
│    },                                                  │
│    conversation_history: [                             │
│      {role: "user", content: "..."},                    │
│      {role: "assistant", content: "..."}              │
│    ]                                                   │
│  }                                                     │
└─────────────────────────────────────────────────────────┘
```

---

## 10. Conditional Routing Logic

```
                    Validate Node
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
    [is_valid]    [has_errors]    [max_attempts]
         │               │               │
         │               │               │
    Continue         Refine          Human Review
         │               │               │
         │               │               │
         └───────────────┴───────────────┘
                         │
                         ▼
                    Format Response
```

---

These diagrams illustrate how LangGraph transforms the linear RAGSQL pipeline into a sophisticated, stateful workflow with conditional routing, error recovery, and human-in-the-loop capabilities.

