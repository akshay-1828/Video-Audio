"""
config.py — Application configuration
Loads environment variables and provides centralized settings.
"""

import os
from dotenv import load_dotenv

# Load .env file from the backend directory
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))


class Settings:
    """Central configuration for the Video Note Extractor."""

    # --- Groq ---
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # --- Whisper ---
    WHISPER_MODEL: str = os.getenv("WHISPER_MODEL", "base")

    # --- File paths ---
    BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))
    UPLOAD_DIR: str = os.path.join(BASE_DIR, "temp_uploads")
    AUDIO_DIR: str = os.path.join(BASE_DIR, "temp_audio")

    # --- Chunking ---
    CHUNK_SIZE: int = 500       # Max tokens per chunk
    CHUNK_OVERLAP: int = 50     # Overlap between chunks

    # --- Vector DB ---
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    TOP_K_RESULTS: int = 5      # Number of chunks to retrieve for RAG


# Singleton settings instance
settings = Settings()

# Create temp directories if they don't exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.AUDIO_DIR, exist_ok=True)
