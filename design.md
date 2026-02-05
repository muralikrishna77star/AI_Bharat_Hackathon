# System Design

## Architecture Overview

The AI Bharat Patent Processing System follows a modular, layered architecture designed for extensibility and maintainability.

```
┌─────────────────────────────────────────┐
│         API/User Interface               │
└──────────────┬──────────────────────────┘
               │
┌──────────────┴──────────────────────────┐
│      Application Logic Layer             │
│  ┌──────────────┐  ┌─────────────────┐  │
│  │  Ingestion   │  │  OCR Extraction │  │
│  │   Module     │  │     Module      │  │
│  └──────────────┘  └─────────────────┘  │
│  ┌──────────────┐  ┌─────────────────┐  │
│  │    Image     │  │   Vector Search │  │
│  │  Processing  │  │     Module      │  │
│  └──────────────┘  └─────────────────┘  │
└──────────────┬──────────────────────────┘
               │
┌──────────────┴──────────────────────────┐
│      Data Access & Integration Layer     │
│  ┌──────────────┐  ┌─────────────────┐  │
│  │ PostgreSQL   │  │    Qdrant      │  │
│  │  Database    │  │  Vector Store  │  │
│  └──────────────┘  └─────────────────┘  │
│  ┌──────────────┐  ┌─────────────────┐  │
│  │  File System │  │  External APIs  │  │
│  └──────────────┘  └─────────────────┘  │
└──────────────────────────────────────────┘
```

## Module Descriptions

### 1. Configuration Module (`config.py`)
**Responsibility**: Centralized configuration management

**Components**:
- API key management (OpenAI, HuggingFace)
- Database configuration (PostgreSQL connection parameters)
- Vector database configuration (Qdrant URL)
- Model specifications (embedding model, OCR model)

**Design Pattern**: Singleton configuration loader using environment variables

**Environment Variables Required**:
```
OPENAI_API_KEY=<your_openai_key>
HUGGINGFACE_API_KEY=<your_hf_key>
DB_HOST=localhost          (default: localhost)
DB_PORT=5432              (default: 5432)
DB_NAME=patents_db        (default: patents_db)
VECTOR_DB_URL=http://localhost:6333
```

### 2. Data Ingestion Module (`data_ingestion.py`)
**Responsibility**: Handle document upload and storage

**Key Classes**:
- `PatentIngestion`: Main class for document management

**Methods**:
- `upload_patent(file_path, patent_id)`: Upload document and store metadata
  - Input: file path, unique patent identifier
  - Output: metadata dictionary with upload timestamp, storage location, file size
  - Process: Copies file to storage, stores metadata

- `list_patents()`: Retrieve all stored patent identifiers
  - Output: List of patent document names

**Storage Strategy**:
- File-based storage for documents
- Metadata stored in PostgreSQL
- Directory structure: `/storage/<patent_id>.<ext>`

### 3. OCR Extraction Module (`ocr_extraction.py`)
**Responsibility**: Extract text from images and documents

**Key Classes**:
- `PatentOCR`: Main OCR processing class

**Methods**:
- `extract_text(file_path)`: Simple text extraction
  - Input: Patent document path
  - Output: Extracted text string
  - Uses PaddleOCR with angle classification enabled

- `extract_with_metadata(file_path)`: Detailed extraction with confidence scores
  - Input: Patent document path
  - Output: Dictionary with text, confidence scores, page count
  - Provides quality metrics for each text segment

**Configuration**:
- Model: PaddleOCR with angle classifier for document orientation
- Language: English (expandable to multi-language)
- Computing: GPU acceleration when available

### 4. Image Processing Module (`Print_Folder_AllJPGs_SinglePDF.py`)
**Responsibility**: Image batch processing and PDF conversion

**Key Functions**:
- `crop_images_and_create_pdf(input_folder, output_pdf_path, inches_to_crop_bottom)`:
  - Input: Folder path, output PDF path, crop dimension in inches
  - Process: 
    1. Create temporary folder for cropped images
    2. Find all JPG/JPEG files in directory
    3. Crop specified inches from bottom
    4. Convert to RGB format
    5. Combine into single PDF
  - Output: PDF file at specified location

**Features**:
- DPI awareness (96 pixels per inch standard)
- Image validation and format conversion
- Error handling for invalid/corrupted images
- Logical sorting of image files

## Data Models

### PatentMetadata
```python
{
    "patent_id": str,           # Unique identifier
    "file_path": str,           # Storage location
    "uploaded_at": str,         # ISO timestamp
    "file_size": int,           # Bytes
    "original_filename": str,   # Original name
    "file_format": str          # pdf, jpg, etc
}
```

### OCRResult
```python
{
    "text": str,                # Extracted text
    "confidence": [float],      # Confidence scores per segment
    "page_count": int,          # Number of pages processed
    "extraction_timestamp": str # ISO timestamp
}
```

### VectorizedPatent
```python
{
    "patent_id": str,
    "embedding": [float],       # 384-dimensional (MiniLM-L6-v2)
    "text_snippet": str,        # Text chunk
    "chunk_index": int,
    "similarity_score": float   # For search results
}
```

## Data Flow

### Document Processing Pipeline
```
1. Upload Document
   ↓
2. Store File & Metadata (DB)
   ↓
3. Extract Text (OCR)
   ↓
4. Generate Embeddings
   ↓
5. Store in Vector DB
   ↓
6. Mark Processing Complete
```

### Search Pipeline
```
1. User Query
   ↓
2. Generate Query Embedding
   ↓
3. Vector Similarity Search (Qdrant)
   ↓
4. Retrieve Full Document Text (PostgreSQL)
   ↓
5. Rank & Return Results
```

## Database Schema

### PostgreSQL Tables

**patents**
```sql
CREATE TABLE patents (
    patent_id VARCHAR PRIMARY KEY,
    filename VARCHAR NOT NULL,
    file_path VARCHAR NOT NULL,
    file_size INTEGER,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    file_format VARCHAR,
    status VARCHAR DEFAULT 'pending'  -- pending, processing, completed
);

CREATE TABLE patent_text (
    id SERIAL PRIMARY KEY,
    patent_id VARCHAR REFERENCES patents(patent_id),
    page_number INTEGER,
    extracted_text TEXT,
    confidence FLOAT,
    processing_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## External Service Integration

### Vector Database (Qdrant)
- **Purpose**: Semantic similarity search
- **Connection**: HTTP REST API at `VECTOR_DB_URL`
- **Embedding Model**: `all-MiniLM-L6-v2` (384-dimensional vectors)
- **Collection**: Patents vector collection

### OpenAI API
- **Use Cases**: Advanced embeddings, text refinement, analysis
- **Authentication**: API key via `OPENAI_API_KEY`

### HuggingFace API
- **Use Cases**: Model access, fine-tuning capabilities
- **Authentication**: API key via `HUGGINGFACE_API_KEY`

## Error Handling Strategy

1. **File Processing Errors**
   - Invalid file format → Log and skip
   - Corrupted images → Graceful degradation
   - OCR failures → Retry with fallback models

2. **Database Errors**
   - Connection failures → Retry with exponential backoff
   - Constraint violations → Validation layer checks

3. **API Errors**
   - Rate limiting → Queue and retry
   - Authentication failure → Alert and log

4. **Processing Errors**
   - Embedding generation failures → Store with empty embedding
   - PDF conversion failures → Keep original image

## Deployment Considerations

### Requirements
- Python 3.8+ environment
- PostgreSQL 12+ database
- Qdrant vector database instance
- Minimum 4GB RAM (8GB recommended)
- GPU support optional (NVIDIA CUDA for PaddleOCR acceleration)

### Configuration
- Environment variables for API keys and database credentials
- Configurable storage paths
- Tunable parameters (DPI, crop dimensions, embedding model)

### Scalability Options
- Horizontal scaling: Multiple worker instances
- Async processing: Queue-based document processing
- Caching: Redis for frequently accessed results
- Load balancing: API gateway for concurrent requests

## Security Considerations

- **API Keys**: Never commit to version control
- **Database**: Use encrypted connections (SSL/TLS)
- **File Upload**: Validate file types and sizes
- **Data Protection**: Encrypt sensitive patent documents at rest
- **Access Control**: Implement authentication and authorization

## Future Enhancements

### Short Term
- Web API wrapper (FastAPI/Flask)
- Async document processing
- Batch job management
- Progress tracking for long-running operations

### Medium Term
- Pattern recognition in patent text
- Patent classification system
- Similarity-based patent recommendations
- Advanced search filters

### Long Term
- Machine learning model fine-tuning
- Patent novelty detection
- Integration with global patent databases
- Multi-language support (50+ languages)
- Real-time collaborative analysis platform
