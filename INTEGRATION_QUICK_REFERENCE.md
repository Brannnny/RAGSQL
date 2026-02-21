# Quick Reference: Frontend Chatbot + OpenCLIP Integration

## 🎯 Key Integration Points

### 1. Frontend Chatbot → Backend API

**Connection Method:**
- REST API for standard requests
- WebSocket/SSE for streaming responses
- File upload for images

**Main Endpoints:**
```
POST   /api/chat/query              # Text query
POST   /api/chat/multimodal-query   # Text + Image query
POST   /api/image/upload            # Upload schema diagram
WebSocket /api/chat/stream          # Streaming SQL generation
```

**Frontend Tech Stack:**
- React + TypeScript (recommended)
- OR Streamlit (quick prototype)
- OR Next.js (full-stack)

---

### 2. OpenCLIP → Vector Store

**Integration Flow:**
```
Image Upload → OpenCLIP Vision Encoder → Image Embeddings → PostgreSQL pgvector
```

**Key Components:**
- `rag/openclip/encoder.py` - OpenCLIP model wrapper
- `rag/openclip/schema_extractor.py` - Extract schema from images
- Enhanced `rag/store.py` - Store image embeddings

**Use Cases:**
1. Extract schema from database diagrams
2. Multi-modal query understanding (text + image)
3. Visual schema indexing and retrieval

---

### 3. Enhanced RAG Pipeline

**Current Flow:**
```
Query → Embed → Retrieve → Generate → Validate
```

**Enhanced Flow (with OpenCLIP):**
```
[Text Query] → Text Embed → Retrieve
[Image] → OpenCLIP Encode → Image Embed → Retrieve
[Both] → Multi-modal Search → Combined Results → Generate → Validate
```

---

## 📁 New File Structure

```
RAGSQL/
├── api/                          # NEW: FastAPI backend
│   ├── main.py
│   ├── routes/
│   │   ├── chat.py
│   │   ├── image.py
│   │   └── schema.py
│   └── services/
│       └── chat_service.py
│
├── rag/
│   ├── openclip/                 # NEW: OpenCLIP integration
│   │   ├── encoder.py
│   │   ├── image_processor.py
│   │   └── schema_extractor.py
│   ├── store.py                  # MODIFY: Add image embeddings
│   └── retrieve.py               # MODIFY: Multi-modal retrieval
│
├── frontend/                     # NEW: React frontend
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.tsx
│   │   │   ├── ImageUpload.tsx
│   │   │   └── SQLDisplay.tsx
│   │   └── services/
│   │       └── api.ts
│   └── package.json
│
└── main.py                       # MODIFY: Add API wrapper
```

---

## 🔧 Required Dependencies

### Backend (add to requirements.txt)
```txt
open-clip-torch>=2.20.0
torch>=2.0.0
torchvision>=0.15.0
Pillow>=10.0.0
python-multipart>=0.0.6
websockets>=12.0
opencv-python>=4.8.0
```

### Frontend (package.json)
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "@monaco-editor/react": "^4.6.0",
    "axios": "^1.6.0",
    "socket.io-client": "^4.6.0"
  }
}
```

---

## 🔄 Data Flow Examples

### Example 1: Text Query (Chat Interface)
```
User types: "How many customers?"
    ↓
Frontend → POST /api/chat/query
    ↓
RAGSQL.generate_sql(query)
    ↓
Response: {sql: "SELECT COUNT(*) FROM customers;"}
    ↓
Frontend displays SQL in chat
```

### Example 2: Image Upload + Schema Extraction
```
User uploads: database_diagram.png
    ↓
Frontend → POST /api/image/upload
    ↓
OpenCLIP.encode_image(image)
    ↓
SchemaExtractor.extract_schema(image)
    ↓
Index schema into vector store
    ↓
Response: Schema extracted and indexed
```

### Example 3: Multi-Modal Query
```
User: "Show customers from this diagram" + [image]
    ↓
Frontend → POST /api/chat/multimodal-query
    ↓
Backend:
  - OpenCLIP.encode_image(image)
  - Embedder.embed(text)
    ↓
Multi-modal search in vector store
    ↓
Generate SQL with enhanced context
    ↓
Response: SQL query
```

---

## 🎨 Frontend Component Examples

### ChatInterface Component
```typescript
<ChatInterface
  sessionId={sessionId}
  onSQLGenerated={(sql) => console.log(sql)}
/>
```

### ImageUpload Component
```typescript
<ImageUpload
  onUpload={async (file) => {
    const response = await uploadImage(file);
    // Handle response
  }}
  maxSize={10} // MB
/>
```

### SQLDisplay Component
```typescript
<SQLDisplay
  sql={generatedSQL}
  validation={validationResult}
  onCopy={() => copyToClipboard(sql)}
/>
```

---

## 🗄️ Database Schema Updates

### Add Image Support to schema_chunks Table
```sql
ALTER TABLE schema_chunks 
ADD COLUMN image_embedding vector(512),  -- OpenCLIP dimension
ADD COLUMN image_url TEXT,
ADD COLUMN image_source TEXT,
ADD COLUMN is_multimodal BOOLEAN DEFAULT FALSE;
```

---

## ⚙️ Configuration Updates

### Add to .env
```env
# OpenCLIP
OPENCLIP_MODEL=ViT-B-32
OPENCLIP_PRETRAINED=openai

# Frontend
FRONTEND_URL=http://localhost:3000
CORS_ORIGINS=http://localhost:3000

# Image Processing
MAX_IMAGE_SIZE_MB=10
ALLOWED_IMAGE_TYPES=jpg,jpeg,png,webp
```

---

## 🚀 Implementation Order

1. **Backend API** (FastAPI endpoints)
   - Chat endpoints
   - Image upload endpoint
   - Session management

2. **OpenCLIP Integration**
   - Install OpenCLIP
   - Create encoder module
   - Schema extraction from images

3. **Vector Store Enhancement**
   - Add image embedding column
   - Multi-modal search methods

4. **Frontend Development**
   - React setup
   - Chat interface
   - Image upload component

5. **Integration & Testing**
   - End-to-end testing
   - Error handling
   - Performance optimization

---

## 📊 Architecture Summary

```
┌─────────────┐
│  Frontend   │  React Chat Interface
│  (React)    │  - Message input
└──────┬──────┘  - Image upload
       │         - SQL display
       │ HTTP/WebSocket
       ↓
┌─────────────┐
│  Backend    │  FastAPI
│  (FastAPI)  │  - /api/chat/query
└──────┬──────┘  - /api/image/upload
       │
       ↓
┌─────────────┐
│  RAGSQL     │  Core System
│  Core       │  - Retriever (enhanced)
└──────┬──────┘  - Generator
       │         - Validator
       ↓
┌─────────────┐
│  OpenCLIP   │  Vision-Language Model
│  Encoder    │  - Image embeddings
└──────┬──────┘  - Schema extraction
       │
       ↓
┌─────────────┐
│ PostgreSQL  │  Vector Store
│  pgvector   │  - Text embeddings
└─────────────┘  - Image embeddings
                 - Multi-modal search
```

---

## 🔍 Key Design Decisions

1. **Frontend Framework**: React recommended for flexibility, Streamlit for quick prototyping
2. **Real-time**: WebSocket for streaming, SSE as alternative
3. **OpenCLIP Model**: ViT-B-32 (balanced), ViT-L-14 (better quality, slower)
4. **Image Storage**: Store in filesystem or S3, store URLs in database
5. **Session Management**: In-memory (dev) or Redis (production)

---

## 📝 Notes

- OpenCLIP models are large (~500MB-2GB), download on first use
- Image processing adds latency, consider async processing
- Multi-modal search requires careful embedding dimension matching
- Frontend can be deployed separately or served from FastAPI static files

---

For detailed implementation, see `ARCHITECTURE_FRONTEND_OPENCLIP.md`


