"""
main.py — FastAPI application for Video Note Extractor.

This is the entry point for the backend. It provides REST API endpoints for:
  - Processing YouTube URLs (/api/process-url)
  - Processing uploaded video files (/api/process-upload)
  - Chatting with the video via RAG (/api/chat)
  - Searching within the transcript (/api/search-transcript)
  - Downloading notes as PDF (/api/download-pdf)

Run with:
  uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

import os
import shutil
import traceback
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from config import settings
from services.audio_extractor import extract_from_youtube, extract_from_upload
from services.transcriber import transcribe
from services.chunker import chunk_transcript
from services.vector_store import VectorStore
from services.summarizer import generate_notes, chat_with_video
from services.pdf_export import export_notes_to_pdf

# ─────────────────────────────────────────────
# FastAPI App Setup
# ─────────────────────────────────────────────

app = FastAPI(
    title="Video Note Extractor API",
    description="Extract structured notes from YouTube videos or uploaded video files.",
    version="1.0.0",
)

# Enable CORS so the React frontend can call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# In-Memory State (per-session, single-user demo)
# ─────────────────────────────────────────────

# Stores the current video's data so chat/search can reuse it
_session = {
    "transcript": "",
    "segments": [],
    "chunks": [],
    "notes": {},
    "vector_store": None,
}


# ─────────────────────────────────────────────
# Request / Response Models
# ─────────────────────────────────────────────

class URLRequest(BaseModel):
    url: str


class ChatRequest(BaseModel):
    question: str


class SearchRequest(BaseModel):
    query: str


class PDFRequest(BaseModel):
    notes: dict
    title: str = "Video Notes"


# ─────────────────────────────────────────────
# Helper: Full Processing Pipeline
# ─────────────────────────────────────────────

def _run_pipeline(audio_path: str) -> dict:
    """
    Run the complete processing pipeline on an audio file:
    1. Transcribe → 2. Chunk → 3. Embed → 4. Summarize

    Returns the generated notes dictionary.
    """
    # Step 1: Transcribe audio to text
    print("[Pipeline] Step 1/4: Transcribing audio...")
    result = transcribe(audio_path)
    _session["transcript"] = result["text"]
    _session["segments"] = result["segments"]

    # Step 2: Chunk the transcript
    print("[Pipeline] Step 2/4: Chunking transcript...")
    chunks = chunk_transcript(result["segments"])
    _session["chunks"] = chunks

    # Step 3: Create embeddings and store in FAISS
    print("[Pipeline] Step 3/4: Creating embeddings & vector index...")
    store = VectorStore()
    store.add_chunks(chunks)
    _session["vector_store"] = store

    # Step 4: Generate structured notes with Gemini
    print("[Pipeline] Step 4/4: Generating notes with Gemini...")
    notes = generate_notes(result["text"], result["segments"])
    _session["notes"] = notes

    # Clean up audio file
    try:
        os.remove(audio_path)
    except OSError:
        pass

    return {
        "notes": notes,
        "transcript": result["text"],
        "segment_count": len(result["segments"]),
        "chunk_count": len(chunks),
    }


# ─────────────────────────────────────────────
# API Endpoints
# ─────────────────────────────────────────────

@app.get("/")
def root():
    """Health check endpoint."""
    return {"status": "ok", "message": "Video Note Extractor API is running."}


@app.post("/api/process-url")
def process_youtube_url(request: URLRequest):
    """
    Process a YouTube video URL.

    1. Downloads audio from the YouTube video.
    2. Runs the full pipeline (transcribe → chunk → embed → summarize).
    3. Returns structured notes.
    """
    try:
        print(f"[API] Processing YouTube URL: {request.url}")

        # Extract audio from YouTube
        audio_path = extract_from_youtube(request.url)

        # Run the pipeline
        result = _run_pipeline(audio_path)

        return {"success": True, **result}

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/process-upload")
async def process_uploaded_video(file: UploadFile = File(...)):
    """
    Process an uploaded video file.

    1. Saves the uploaded file temporarily.
    2. Extracts audio from the video.
    3. Runs the full pipeline (transcribe → chunk → embed → summarize).
    4. Returns structured notes.
    """
    try:
        print(f"[API] Processing uploaded file: {file.filename}")

        # Save uploaded file
        upload_path = os.path.join(settings.UPLOAD_DIR, file.filename)
        with open(upload_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        # Extract audio
        audio_path = extract_from_upload(upload_path)

        # Clean up uploaded file
        try:
            os.remove(upload_path)
        except OSError:
            pass

        # Run the pipeline
        result = _run_pipeline(audio_path)

        return {"success": True, **result}

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat")
def chat_endpoint(request: ChatRequest):
    """
    Chat with the video using RAG.

    Retrieves relevant transcript chunks from FAISS,
    then sends them as context to Gemini along with the user's question.
    """
    try:
        store = _session.get("vector_store")
        if store is None or store.index is None:
            raise HTTPException(
                status_code=400,
                detail="No video has been processed yet. Please process a video first."
            )

        # Retrieve relevant chunks
        relevant_chunks = store.search(request.question)

        # Generate answer
        answer = chat_with_video(request.question, relevant_chunks)

        return {
            "success": True,
            "answer": answer,
            "sources": [
                {
                    "text": c["text"][:200] + "..." if len(c["text"]) > 200 else c["text"],
                    "start_time": c.get("start_time", 0),
                    "end_time": c.get("end_time", 0),
                }
                for c in relevant_chunks
            ],
        }

    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/search-transcript")
def search_transcript(request: SearchRequest):
    """
    Full-text search within the transcript.

    Returns all chunks that contain the search query.
    """
    try:
        store = _session.get("vector_store")
        if store is None:
            raise HTTPException(
                status_code=400,
                detail="No video has been processed yet."
            )

        results = store.search_text(request.query)

        return {
            "success": True,
            "query": request.query,
            "results": results,
            "count": len(results),
        }

    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/download-pdf")
def download_pdf(request: PDFRequest):
    """
    Generate and download notes as a PDF file.
    """
    try:
        filepath = export_notes_to_pdf(request.notes, request.title)
        return FileResponse(
            filepath,
            media_type="application/pdf",
            filename="video_notes.pdf",
        )

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
