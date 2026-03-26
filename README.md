# 🎬 Video Note Extractor

Transform any YouTube video or uploaded video into structured, AI-powered notes.

> **Built with:** FastAPI · React + Vite · OpenAI Whisper · FAISS · Google Gemini

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔗 YouTube URL | Paste a YouTube link to process |
| 📁 Video Upload | Upload any video file (MP4, AVI, MKV, etc.) |
| 🗣️ Transcription | Speech-to-text using OpenAI Whisper |
| 🧠 RAG Pipeline | Chunking + embeddings + FAISS vector search |
| 📝 Structured Notes | Summary, key points, timestamps, action items |
| 💬 Chat with Video | Ask questions and get AI-powered answers |
| 🔍 Transcript Search | Full-text search within the transcript |
| 📄 PDF Export | Download your notes as a clean PDF |

---

## 📋 Prerequisites

Before you begin, make sure you have:

- **Python 3.10+** — [Download](https://www.python.org/downloads/)
- **Node.js 18+** — [Download](https://nodejs.org/)
- **FFmpeg** — Required for audio extraction
  - **Windows:** `winget install FFmpeg` or download from [ffmpeg.org](https://ffmpeg.org/download.html)
  - **macOS:** `brew install ffmpeg`
  - **Linux:** `sudo apt install ffmpeg`
- **Google Gemini API Key** — [Get one free](https://aistudio.google.com/app/apikey)

---

## 🚀 Setup Instructions

### 1. Clone / Navigate to the project

```bash
cd videoaudio
```

### 2. Backend Setup

```bash
# Navigate to backend
cd backend

# Create a virtual environment (recommended)
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up your API key
copy .env.example .env
# Then edit .env and paste your GOOGLE_API_KEY
```

### 3. Frontend Setup

```bash
# Open a new terminal, navigate to frontend
cd frontend

# Install dependencies
npm install
```

### 4. Run the App

**Terminal 1 — Start the backend:**
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 — Start the frontend:**
```bash
cd frontend
npm run dev
```

### 5. Open the App

Visit **http://localhost:5173** in your browser.

---

## 🔑 API Key Setup

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click **"Create API Key"**
3. Copy the key
4. Paste it in `backend/.env`:

```env
GOOGLE_API_KEY=your_actual_key_here
```

---

## 🏗️ Project Structure

```
videoaudio/
├── backend/
│   ├── main.py                # FastAPI app & API routes
│   ├── config.py              # Configuration & env vars
│   ├── requirements.txt       # Python dependencies
│   ├── .env.example           # API key template
│   └── services/
│       ├── audio_extractor.py # yt-dlp + ffmpeg audio extraction
│       ├── transcriber.py     # Whisper speech-to-text
│       ├── chunker.py         # Transcript chunking
│       ├── vector_store.py    # FAISS embeddings & search
│       ├── summarizer.py      # Gemini AI summarization
│       └── pdf_export.py      # PDF generation
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx            # Main app component
│       ├── App.css            # Premium dark theme
│       ├── main.jsx           # Entry point
│       └── components/
│           ├── VideoInput.jsx       # URL + upload input
│           ├── ResultsPanel.jsx     # Tabbed notes display
│           ├── ChatPanel.jsx        # Chat with video
│           └── TranscriptSearch.jsx # Transcript search
└── README.md
```

---

## 🔄 System Architecture

```
YouTube URL / Upload
        │
        ▼
  Audio Extraction (yt-dlp / ffmpeg)
        │
        ▼
  Speech-to-Text (Whisper)
        │
        ▼
  Chunk Transcript (overlapping windows)
        │
        ▼
  Create Embeddings (sentence-transformers)
        │
        ▼
  Store in FAISS Vector Index
        │
        ▼
  Retrieve Context + Send to Gemini AI
        │
        ▼
  Structured Notes (JSON)
```

---

## 📡 API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/api/process-url` | POST | Process a YouTube URL |
| `/api/process-upload` | POST | Process an uploaded video file |
| `/api/chat` | POST | Ask questions about the video (RAG) |
| `/api/search-transcript` | POST | Search within the transcript |
| `/api/download-pdf` | POST | Download notes as PDF |

---

## ⚙️ Configuration

Edit `backend/.env` to customize:

| Variable | Default | Description |
|---|---|---|
| `GOOGLE_API_KEY` | (required) | Your Gemini API key |
| `WHISPER_MODEL` | `base` | Whisper model size: `tiny`, `base`, `small`, `medium`, `large` |

Larger Whisper models are more accurate but slower and use more memory.

---

## 📝 License

MIT — Feel free to use this project for learning, portfolio, or production.
