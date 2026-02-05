import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")

# Database
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 5432))
DB_NAME = os.getenv("DB_NAME", "patents_db")

# Vector Store
VECTOR_DB_URL = os.getenv("VECTOR_DB_URL", "http://localhost:6333")

# Models
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
OCR_MODEL = "paddleocr"
