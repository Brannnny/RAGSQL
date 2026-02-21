# Architecture Plan: Frontend Chatbot + OpenCLIP Integration

This document outlines how to incorporate a frontend chatbot interface and OpenCLIP vision-language model into the RAGSQL project.

## Table of Contents
1. [Overview](#overview)
2. [Frontend Chatbot Architecture](#frontend-chatbot-architecture)
3. [OpenCLIP Integration Strategy](#openclip-integration-strategy)
4. [System Architecture Diagram](#system-architecture-diagram)
5. [Implementation Components](#implementation-components)
6. [Data Flow](#data-flow)
7. [API Endpoints Design](#api-endpoints-design)
8. [Frontend Components](#frontend-components)
9. [Dependencies & Setup](#dependencies--setup)

---

## Overview

### Goals
- **Frontend Chatbot**: Provide an interactive web interface for users to query the RAGSQL system
- **OpenCLIP Integration**: Enable multi-modal understanding (text + images) for schema extraction and query understanding
- **Enhanced RAG**: Support visual schema diagrams and image-based queries alongside text

### Use Cases
1. **Text-to-SQL**: User types natural language query → System generates SQL
2. **Image-to-SQL**: User uploads database diagram → System extracts schema → User queries → System generates SQL
3. **Multi-modal Query**: User provides text query + reference image → System uses both for better context
4. **Conversational SQL**: Maintain chat history and context across multiple queries

---

## Frontend Chatbot Architecture

### Technology Stack Options

**Option 1: React + FastAPI (Recommended)**
- **Frontend**: React with TypeScript, Material-UI or Tailwind CSS
- **Backend API**: FastAPI (already in requirements)
- **Real-time**: WebSocket or Server-Sent Events (SSE) for streaming responses
- **State Management**: React Context or Zustand

**Option 2: Streamlit (Quick Prototype)**
- **Frontend**: Streamlit (Python-based, simpler setup)
- **Backend**: FastAPI endpoints called from Streamlit
- **Pros**: Faster development, built-in chat components
- **Cons**: Less customizable, heavier for production

**Option 3: Next.js + FastAPI**
- **Frontend**: Next.js with React Server Components
- **Backend**: FastAPI
- **Pros**: Full-stack framework, SEO-friendly, modern
- **Cons**: More complex setup

### Frontend Structure (React Example)

```
frontend/
├── src/
│   ├── components/
│   │   ├── ChatInterface.tsx       # Main chat UI
│   │   ├── MessageList.tsx          # Chat message history
│   │   ├── MessageInput.tsx         # Input with image upload
│   │   ├── SQLDisplay.tsx           # Formatted SQL output
│   │   ├── SchemaVisualizer.tsx     # Visual schema display
│   │   └── ImageUpload.tsx          # Image upload component
│   ├── services/
│   │   ├── api.ts                   # API client
│   │   └── websocket.ts             # WebSocket client
│   ├── hooks/
│   │   ├── useChat.ts               # Chat state management
│   │   └── useSQLGeneration.ts      # SQL generation hook
│   ├── types/
│   │   └── index.ts                 # TypeScript types
│   └── App.tsx
├── package.json
└── tsconfig.json
```

### Key Frontend Features
- **Chat Interface**: Message bubbles, typing indicators, message history
- **Image Upload**: Drag-and-drop or file picker for schema diagrams
- **SQL Syntax Highlighting**: Code editor component (e.g., Monaco Editor)
- **Schema Visualization**: Display retrieved schema chunks visually
- **Streaming Responses**: Show SQL generation in real-time
- **Error Handling**: User-friendly error messages
- **Session Management**: Persist chat history in localStorage or backend

---

## OpenCLIP Integration Strategy

### What is OpenCLIP?
OpenCLIP is a vision-language model that:
- Encodes images and text into a shared embedding space
- Enables semantic search across both modalities
- Can understand relationships between visual and textual information

### Integration Points

#### 1. **Schema Extraction from Images**
```
User uploads database diagram image
    ↓
OpenCLIP vision encoder → Image embeddings
    ↓
Extract schema information (tables, relationships)
    ↓
Convert to structured schema format
    ↓
Index into vector store alongside text schemas
```

#### 2. **Multi-Modal Query Understanding**
```
User query: "Show me customers from this diagram" + [image]
    ↓
OpenCLIP encodes both text and image
    ↓
Search vector store using multi-modal embeddings
    ↓
Retrieve relevant schema chunks (text + visual)
    ↓
Generate SQL with enhanced context
```

#### 3. **Visual Schema Indexing**
- Store visual representations of schemas (ER diagrams, table structures)
- Generate embeddings for schema diagrams
- Enable retrieval by visual similarity

### OpenCLIP Module Structure

```
rag/
├── openclip/
│   ├── __init__.py
│   ├── encoder.py          # OpenCLIP encoder wrapper
│   ├── image_processor.py  # Image preprocessing
│   ├── schema_extractor.py # Extract schema from images
│   └── multimodal_embed.py # Multi-modal embedding generation
```

### OpenCLIP Workflow

1. **Image Upload** → Preprocess image (resize, normalize)
2. **Vision Encoding** → Generate image embeddings using OpenCLIP
3. **Text Encoding** → Generate text embeddings (can use same model)
4. **Unified Search** → Search vector store with combined embeddings
5. **Schema Extraction** → Use vision-language understanding to parse diagrams

---

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React/Next.js)                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Chat UI      │  │ Image Upload │  │ SQL Display   │     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
│         │                 │                  │              │
│         └─────────────────┼──────────────────┘              │
│                           │                                  │
└───────────────────────────┼──────────────────────────────────┘
                            │ HTTP/WebSocket
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    Backend API (FastAPI)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ /chat        │  │ /upload-image │  │ /generate-sql │     │
│  │ /stream      │  │ /extract-schema│ │ /validate     │     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
│         │                 │                  │              │
└─────────┼─────────────────┼──────────────────┼──────────────┘
          │                 │                  │
          ↓                 ↓                  ↓
┌─────────────────────────────────────────────────────────────┐
│                    RAGSQL Core System                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ OpenCLIP     │  │ Retriever    │  │ Generator    │     │
│  │ Encoder      │  │ (Multi-modal)│  │ (OpenAI LLM) │     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
│         │                 │                  │              │
│         └─────────────────┼──────────────────┘              │
│                           │                                  │
└───────────────────────────┼──────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              PostgreSQL Vector Store (pgvector)              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Text         │  │ Image        │  │ Multi-modal   │     │
│  │ Embeddings   │  │ Embeddings   │  │ Embeddings   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

---

## Implementation Components

### 1. Backend API Layer (`api/`)

```
api/
├── __init__.py
├── main.py                 # FastAPI app
├── routes/
│   ├── chat.py            # Chat endpoints
│   ├── schema.py          # Schema management
│   ├── image.py           # Image upload/processing
│   └── sql.py             # SQL generation
├── models/
│   ├── request.py         # Request models
│   └── response.py        # Response models
├── services/
│   ├── chat_service.py    # Chat session management
│   └── session_manager.py # Session handling
└── middleware/
    ├── cors.py            # CORS configuration
    └── auth.py            # Authentication (optional)
```

### 2. OpenCLIP Integration (`rag/openclip/`)

```
rag/openclip/
├── __init__.py
├── encoder.py             # OpenCLIP model wrapper
├── image_processor.py     # Image preprocessing
├── schema_extractor.py    # Extract schema from images
└── multimodal_embed.py    # Multi-modal embeddings
```

### 3. Enhanced Vector Store

- Extend `rag/store.py` to support:
  - Image embeddings (OpenCLIP vision encoder)
  - Multi-modal embeddings (combined text + image)
  - Metadata for image sources
  - Cross-modal search capabilities

### 4. Enhanced Retriever

- Extend `rag/retrieve.py` to:
  - Handle image queries
  - Support multi-modal retrieval
  - Combine text and image search results

### 5. Session Management

- Track conversation history
- Maintain context across queries
- Store user-uploaded images
- Version-specific schema selection

---

## Data Flow

### Flow 1: Text Query (Existing + Chat Interface)

```
User types query in chat
    ↓
Frontend → POST /api/chat/query
    ↓
Backend: ChatService
    ↓
RAGSQL.generate_sql(query, session_context)
    ↓
Retriever.retrieve(query) → Vector Store
    ↓
Generator.generate(query, schema_context)
    ↓
Validator.validate(sql)
    ↓
Response → Frontend
    ↓
Display SQL in chat interface
```

### Flow 2: Image Upload + Schema Extraction

```
User uploads database diagram
    ↓
Frontend → POST /api/image/upload
    ↓
Backend: ImageProcessor
    ↓
OpenCLIP.encode_image(image)
    ↓
SchemaExtractor.extract_schema(image, embeddings)
    ↓
Convert to YAML schema format
    ↓
Index schema into vector store
    ↓
Response: Schema extracted, indexed
```

### Flow 3: Multi-Modal Query

```
User: "Show customers from this diagram" + [image]
    ↓
Frontend → POST /api/chat/multimodal-query
    ↓
Backend:
    - OpenCLIP.encode_image(image)
    - Embedder.embed(text_query)
    ↓
Multi-modal search in vector store
    ↓
Retrieve relevant schema chunks (text + visual)
    ↓
Generate SQL with enhanced context
    ↓
Response → Frontend
```

### Flow 4: Streaming Response

```
User query
    ↓
Frontend → WebSocket /api/chat/stream
    ↓
Backend: Stream SQL generation
    ↓
Yield: "Retrieving schema..."
    ↓
Yield: "Generating SQL..."
    ↓
Yield: SQL chunks as they're generated
    ↓
Frontend: Display streaming text
```

---

## API Endpoints Design

### Chat Endpoints

```python
POST   /api/chat/query
Body: {
    "message": "How many customers do we have?",
    "session_id": "uuid",
    "version": "1.0.0"  # optional
}
Response: {
    "sql": "SELECT COUNT(*) FROM customers;",
    "context": "...",
    "validation": {...},
    "metadata": {...}
}

POST   /api/chat/multimodal-query
Body: {
    "message": "Show customers from this diagram",
    "image": base64_encoded_image,
    "session_id": "uuid"
}
Response: {
    "sql": "...",
    "extracted_schema": {...},
    "validation": {...}
}

GET    /api/chat/history/{session_id}
Response: {
    "messages": [
        {"role": "user", "content": "..."},
        {"role": "assistant", "content": "...", "sql": "..."}
    ]
}

WebSocket /api/chat/stream
Messages: {
    "type": "query",
    "message": "...",
    "session_id": "..."
}
Stream: {
    "type": "chunk",
    "content": "...",
    "done": false
}
```

### Image Endpoints

```python
POST   /api/image/upload
Body: FormData with image file
Response: {
    "image_id": "uuid",
    "extracted_schema": {...},
    "status": "indexed"
}

POST   /api/image/extract-schema
Body: {
    "image_id": "uuid" or "image": base64
}
Response: {
    "schema": {
        "version": "extracted-1.0.0",
        "tables": {...}
    },
    "confidence": 0.95
}
```

### Schema Endpoints

```python
GET    /api/schema/versions
Response: {
    "versions": ["1.0.0", "1.1.0"],
    "latest": "1.1.0"
}

POST   /api/schema/index
Body: {
    "version": "1.0.0"
}
Response: {
    "status": "indexed",
    "chunks": 150
}
```

---

## Frontend Components

### ChatInterface Component

```typescript
interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  sql?: string;
  timestamp: Date;
  images?: string[];  // Base64 or URLs
}

interface ChatInterfaceProps {
  sessionId?: string;
  onSQLGenerated?: (sql: string) => void;
}

// Features:
// - Message list with scroll
// - Input field with image upload
// - SQL syntax highlighting
// - Copy SQL button
// - Regenerate button
// - Clear chat button
```

### ImageUpload Component

```typescript
interface ImageUploadProps {
  onUpload: (file: File) => Promise<void>;
  maxSize?: number;  // MB
  acceptedTypes?: string[];
}

// Features:
// - Drag and drop
// - File picker
// - Image preview
// - Progress indicator
// - Error handling
```

### SQLDisplay Component

```typescript
interface SQLDisplayProps {
  sql: string;
  validation?: ValidationResult;
  onCopy?: () => void;
  onExecute?: () => void;  // Optional: execute query
}

// Features:
// - Syntax highlighting (Monaco Editor or Prism)
// - Copy to clipboard
// - Format SQL button
// - Validation indicators (✓/✗)
// - Error/warning display
```

---

## Dependencies & Setup

### Backend Dependencies (Add to requirements.txt)

```txt
# OpenCLIP
open-clip-torch>=2.20.0
torch>=2.0.0
torchvision>=0.15.0
Pillow>=10.0.0

# FastAPI enhancements
fastapi[all]>=0.115.0
python-multipart>=0.0.6
websockets>=12.0
sse-starlette>=2.0.0

# Image processing
opencv-python>=4.8.0
imageio>=2.31.0

# Frontend build (if using React)
# Note: Frontend dependencies in separate package.json
```

### Frontend Dependencies (package.json)

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "@monaco-editor/react": "^4.6.0",
    "axios": "^1.6.0",
    "socket.io-client": "^4.6.0",
    "@mui/material": "^5.15.0",
    "react-dropzone": "^14.2.0"
  },
  "devDependencies": {
    "typescript": "^5.3.0",
    "vite": "^5.0.0",
    "@vitejs/plugin-react": "^4.2.0"
  }
}
```

### Environment Variables (Add to .env)

```env
# OpenCLIP Configuration
OPENCLIP_MODEL=ViT-B-32  # or ViT-L-14, ViT-H-14
OPENCLIP_PRETRAINED=openai  # or laion2b, laion400m

# Frontend Configuration
FRONTEND_URL=http://localhost:3000
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Image Processing
MAX_IMAGE_SIZE_MB=10
ALLOWED_IMAGE_TYPES=jpg,jpeg,png,webp

# Session Management
SESSION_TIMEOUT_MINUTES=60
REDIS_URL=redis://localhost:6379  # Optional: for session storage
```

### Setup Steps

1. **Install OpenCLIP Model**
   ```bash
   # Models are downloaded automatically on first use
   # Or pre-download:
   python -c "import open_clip; open_clip.create_model('ViT-B-32', pretrained='openai')"
   ```

2. **Update Vector Store Schema**
   ```sql
   -- Add image embedding column
   ALTER TABLE schema_chunks 
   ADD COLUMN image_embedding vector(512);  -- OpenCLIP dimension
   
   -- Add image metadata
   ALTER TABLE schema_chunks
   ADD COLUMN image_url TEXT,
   ADD COLUMN image_source TEXT;
   ```

3. **Build Frontend**
   ```bash
   cd frontend
   npm install
   npm run build
   ```

4. **Run Backend with Frontend**
   ```bash
   # Backend
   uvicorn api.main:app --reload --port 8000
   
   # Frontend (development)
   cd frontend
   npm run dev  # Typically runs on port 3000 or 5173
   ```

---

## Integration Points Summary

### 1. **RAGSQL Core** → **API Layer**
   - Wrap `RAGSQL` class in FastAPI endpoints
   - Add session management
   - Add streaming support

### 2. **Vector Store** → **Multi-Modal Support**
   - Extend `VectorStore` to store image embeddings
   - Add cross-modal search methods
   - Update schema to include image metadata

### 3. **Retriever** → **OpenCLIP Integration**
   - Add image encoding to `Retriever`
   - Support multi-modal queries
   - Combine text and image search results

### 4. **Schema Manager** → **Image Schema Extraction**
   - Add method to extract schema from images
   - Convert visual schema to YAML format
   - Index extracted schemas

### 5. **Frontend** → **Backend Communication**
   - REST API for standard requests
   - WebSocket for streaming
   - File upload for images

---

## Next Steps (When Ready to Implement)

1. **Phase 1: Backend API**
   - Create FastAPI application structure
   - Implement basic chat endpoints
   - Add image upload endpoint

2. **Phase 2: OpenCLIP Integration**
   - Install and configure OpenCLIP
   - Create image encoder module
   - Implement schema extraction from images

3. **Phase 3: Frontend Development**
   - Set up React/Next.js project
   - Create chat interface components
   - Connect to backend API

4. **Phase 4: Multi-Modal RAG**
   - Extend vector store for images
   - Update retriever for multi-modal search
   - Test end-to-end flow

5. **Phase 5: Polish & Production**
   - Add error handling
   - Implement authentication (optional)
   - Add monitoring and logging
   - Deploy frontend and backend

---

This architecture maintains your existing RAGSQL system while adding conversational UI and multi-modal capabilities through OpenCLIP.


