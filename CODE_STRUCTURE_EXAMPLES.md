# Code Structure Examples

This document shows example code structures for integrating the frontend chatbot and OpenCLIP. These are **examples only** - not actual implementations.

## Backend API Structure

### `api/main.py` (FastAPI Application)

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import chat, image, schema
from config import settings

app = FastAPI(title="RAGSQL API", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(image.router, prefix="/api/image", tags=["image"])
app.include_router(schema.router, prefix="/api/schema", tags=["schema"])

@app.get("/")
async def root():
    return {"message": "RAGSQL API", "version": "1.0.0"}
```

### `api/routes/chat.py` (Chat Endpoints)

```python
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import Optional
from main import RAGSQL

router = APIRouter()
ragsql = RAGSQL()

class QueryRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    version: Optional[str] = None

class QueryResponse(BaseModel):
    sql: str
    context: str
    validation: dict
    metadata: dict

@router.post("/query", response_model=QueryResponse)
async def generate_sql(request: QueryRequest):
    """Generate SQL from natural language query."""
    result = ragsql.generate_sql(
        query=request.message,
        version=request.version
    )
    return QueryResponse(**result)

@router.websocket("/stream")
async def stream_sql(websocket: WebSocket):
    """Stream SQL generation in real-time."""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            query = data.get("message")
            
            # Stream generation steps
            await websocket.send_json({
                "type": "status",
                "content": "Retrieving schema..."
            })
            
            # ... generation logic ...
            
            await websocket.send_json({
                "type": "sql",
                "content": generated_sql,
                "done": True
            })
    except WebSocketDisconnect:
        pass
```

### `api/routes/image.py` (Image Upload Endpoints)

```python
from fastapi import APIRouter, UploadFile, File
from rag.openclip.schema_extractor import SchemaExtractor
from rag.store import VectorStore

router = APIRouter()
extractor = SchemaExtractor()
vector_store = VectorStore()

@router.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    """Upload and process database diagram image."""
    # Save uploaded file
    image_data = await file.read()
    
    # Extract schema using OpenCLIP
    schema = extractor.extract_from_image(image_data)
    
    # Index extracted schema
    # ... indexing logic ...
    
    return {
        "status": "success",
        "schema": schema,
        "image_id": image_id
    }
```

---

## OpenCLIP Integration

### `rag/openclip/encoder.py` (OpenCLIP Wrapper)

```python
import open_clip
import torch
from PIL import Image
from typing import List, Union
import numpy as np

class OpenCLIPEncoder:
    """Wrapper for OpenCLIP vision-language model."""
    
    def __init__(self, model_name: str = "ViT-B-32", pretrained: str = "openai"):
        """Initialize OpenCLIP model."""
        self.model, _, self.preprocess = open_clip.create_model_and_transforms(
            model_name, 
            pretrained=pretrained
        )
        self.tokenizer = open_clip.get_tokenizer(model_name)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
        self.model.eval()
    
    def encode_image(self, image: Union[Image.Image, np.ndarray, bytes]) -> np.ndarray:
        """Encode image to embedding vector."""
        if isinstance(image, bytes):
            image = Image.open(io.BytesIO(image))
        
        image_tensor = self.preprocess(image).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            image_features = self.model.encode_image(image_tensor)
            image_features = image_features / image_features.norm(dim=-1, keepdim=True)
        
        return image_features.cpu().numpy()[0]
    
    def encode_text(self, text: str) -> np.ndarray:
        """Encode text to embedding vector."""
        text_tokens = self.tokenizer([text]).to(self.device)
        
        with torch.no_grad():
            text_features = self.model.encode_text(text_tokens)
            text_features = text_features / text_features.norm(dim=-1, keepdim=True)
        
        return text_features.cpu().numpy()[0]
    
    def encode_multimodal(self, image, text: str) -> np.ndarray:
        """Encode image and text together."""
        img_emb = self.encode_image(image)
        txt_emb = self.encode_text(text)
        # Combine embeddings (concatenate or average)
        return (img_emb + txt_emb) / 2
```

### `rag/openclip/schema_extractor.py` (Schema Extraction)

```python
from rag.openclip.encoder import OpenCLIPEncoder
from schema.loader import SchemaVersion, Table, Column
import cv2
import pytesseract
from typing import Dict, Any

class SchemaExtractor:
    """Extract database schema from images using OpenCLIP."""
    
    def __init__(self):
        self.encoder = OpenCLIPEncoder()
    
    def extract_from_image(self, image_data: bytes) -> Dict[str, Any]:
        """Extract schema information from database diagram image."""
        # 1. Preprocess image
        image = self._preprocess_image(image_data)
        
        # 2. Use OCR to extract text (table names, column names)
        text = pytesseract.image_to_string(image)
        
        # 3. Use OpenCLIP to understand image structure
        embedding = self.encoder.encode_image(image)
        
        # 4. Parse extracted information
        schema = self._parse_schema_from_text(text, embedding)
        
        return schema
    
    def _preprocess_image(self, image_data: bytes):
        """Preprocess image for better extraction."""
        # Convert to PIL Image
        from PIL import Image
        import io
        image = Image.open(io.BytesIO(image_data))
        
        # Convert to OpenCV format for processing
        img_array = np.array(image)
        # Apply preprocessing (denoise, enhance contrast, etc.)
        # ...
        
        return image
    
    def _parse_schema_from_text(self, text: str, embedding) -> Dict[str, Any]:
        """Parse schema structure from extracted text."""
        # Use LLM or rule-based parsing to extract:
        # - Table names
        # - Column names
        # - Relationships
        # - Data types
        
        # This would use OpenAI or another LLM to parse the text
        # with the help of the image embedding for context
        
        schema = {
            "version": "extracted-1.0.0",
            "tables": {
                # Parsed table structures
            }
        }
        
        return schema
```

---

## Enhanced Vector Store

### `rag/store.py` (Enhanced with Image Support)

```python
# Add to existing VectorStore class

def add_image_chunk(
    self,
    image_embedding: List[float],
    content: str,
    metadata: Dict[str, Any],
    version: str
):
    """Add image-based schema chunk to vector store."""
    with self.conn.cursor() as cur:
        cur.execute("""
            INSERT INTO schema_chunks 
            (content, image_embedding, metadata, version, chunk_type)
            VALUES (%s, %s::vector, %s::jsonb, %s, 'image')
        """, (
            content,
            json.dumps(image_embedding),
            json.dumps(metadata),
            version
        ))
        self.conn.commit()

def search_multimodal(
    self,
    text_embedding: Optional[List[float]] = None,
    image_embedding: Optional[List[float]] = None,
    top_k: int = 5,
    version: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Search using both text and image embeddings."""
    # Combine embeddings or search separately and merge results
    if text_embedding and image_embedding:
        # Weighted combination
        combined_emb = [
            (t * 0.6 + i * 0.4) 
            for t, i in zip(text_embedding, image_embedding)
        ]
        return self.search(combined_emb, top_k, version)
    elif image_embedding:
        # Search using image embedding
        embedding_json = json.dumps(image_embedding)
        query = """
            SELECT content, metadata, version,
                   1 - (image_embedding <=> %s::vector) as similarity
            FROM schema_chunks
            WHERE image_embedding IS NOT NULL
            ORDER BY image_embedding <=> %s::vector
            LIMIT %s
        """
        # ... execute query ...
    else:
        return self.search(text_embedding, top_k, version)
```

---

## Frontend Components

### `frontend/src/components/ChatInterface.tsx`

```typescript
import React, { useState, useEffect } from 'react';
import { MessageList } from './MessageList';
import { MessageInput } from './MessageInput';
import { SQLDisplay } from './SQLDisplay';
import { api } from '../services/api';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  sql?: string;
  timestamp: Date;
}

export const ChatInterface: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);

  const handleSendMessage = async (message: string, image?: File) => {
    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: message,
      timestamp: new Date(),
    };
    setMessages(prev => [...prev, userMessage]);
    setLoading(true);

    try {
      const response = await api.generateSQL({
        message,
        image,
        session_id: sessionId,
      });

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.sql,
        sql: response.sql,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error generating SQL:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-interface">
      <MessageList messages={messages} />
      <MessageInput 
        onSend={handleSendMessage} 
        loading={loading}
      />
    </div>
  );
};
```

### `frontend/src/components/ImageUpload.tsx`

```typescript
import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';

interface ImageUploadProps {
  onUpload: (file: File) => Promise<void>;
  maxSize?: number;
}

export const ImageUpload: React.FC<ImageUploadProps> = ({ 
  onUpload, 
  maxSize = 10 
}) => {
  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (file) {
      await onUpload(file);
    }
  }, [onUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.webp']
    },
    maxSize: maxSize * 1024 * 1024, // Convert MB to bytes
  });

  return (
    <div {...getRootProps()} className="image-upload">
      <input {...getInputProps()} />
      {isDragActive ? (
        <p>Drop the image here...</p>
      ) : (
        <p>Drag & drop an image, or click to select</p>
      )}
    </div>
  );
};
```

### `frontend/src/services/api.ts`

```typescript
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const api = {
  async generateSQL(data: {
    message: string;
    image?: File;
    session_id?: string;
    version?: string;
  }) {
    const formData = new FormData();
    formData.append('message', data.message);
    if (data.image) {
      formData.append('image', data.image);
    }
    if (data.session_id) {
      formData.append('session_id', data.session_id);
    }
    if (data.version) {
      formData.append('version', data.version);
    }

    const response = await axios.post(
      `${API_BASE_URL}/api/chat/multimodal-query`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data;
  },

  async uploadImage(file: File) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await axios.post(
      `${API_BASE_URL}/api/image/upload`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data;
  },
};
```

---

## Enhanced Retriever

### `rag/retrieve.py` (Multi-Modal Support)

```python
# Add to existing Retriever class

def retrieve_multimodal(
    self,
    query: str,
    image: Optional[bytes] = None,
    top_k: Optional[int] = None,
    version: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Retrieve schema chunks using both text and image."""
    from rag.openclip.encoder import OpenCLIPEncoder
    
    encoder = OpenCLIPEncoder()
    
    # Generate embeddings
    text_embedding = self.embedder.embed(query)
    image_embedding = None
    
    if image:
        image_embedding = encoder.encode_image(image)
    
    # Search vector store
    if image_embedding:
        results = self.vector_store.search_multimodal(
            text_embedding=text_embedding,
            image_embedding=image_embedding,
            top_k=top_k or settings.top_k,
            version=version
        )
    else:
        results = self.retrieve(query, top_k, version)
    
    return results
```

---

## Configuration Updates

### `config.py` (Add OpenCLIP Settings)

```python
class Settings(BaseSettings):
    # ... existing settings ...
    
    # OpenCLIP Configuration
    openclip_model: str = "ViT-B-32"
    openclip_pretrained: str = "openai"
    
    # Frontend Configuration
    frontend_url: str = "http://localhost:3000"
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Image Processing
    max_image_size_mb: int = 10
    allowed_image_types: List[str] = ["jpg", "jpeg", "png", "webp"]
    
    class Config:
        env_file = ".env"
```

---

## Database Migration

### `migrations/add_image_support.sql`

```sql
-- Add image embedding column
ALTER TABLE schema_chunks 
ADD COLUMN IF NOT EXISTS image_embedding vector(512);

-- Add image metadata columns
ALTER TABLE schema_chunks
ADD COLUMN IF NOT EXISTS image_url TEXT,
ADD COLUMN IF NOT EXISTS image_source TEXT,
ADD COLUMN IF NOT EXISTS is_multimodal BOOLEAN DEFAULT FALSE;

-- Create index for image embeddings
CREATE INDEX IF NOT EXISTS schema_chunks_image_embedding_idx 
ON schema_chunks USING ivfflat (image_embedding vector_cosine_ops)
WHERE image_embedding IS NOT NULL;
```

---

These are example structures showing how the components would be organized. The actual implementation would need error handling, validation, logging, and production-ready features.


