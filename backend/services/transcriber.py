"""
transcriber.py — Speech-to-text transcription using OpenAI Whisper.

Transcribes audio files and returns both the full transcript text
and segment-level timestamps for precise note generation.
"""

import whisper
from config import settings

# Load the Whisper model once at module level to avoid reloading on every request.
# The model is cached in memory for performance.
_model = None


def _get_model():
    """Lazy-load the Whisper model (avoids slow import-time loading)."""
    global _model
    if _model is None:
        print(f"[Transcriber] Loading Whisper model: {settings.WHISPER_MODEL}")
        _model = whisper.load_model(settings.WHISPER_MODEL)
        print("[Transcriber] Model loaded successfully.")
    return _model


def transcribe(audio_path: str) -> dict:
    """
    Transcribe an audio file to text with timestamps.

    Args:
        audio_path: Path to the WAV audio file.

    Returns:
        Dictionary with:
            - "text": Full transcript as a single string.
            - "segments": List of dicts, each with:
                - "start": Start time in seconds.
                - "end": End time in seconds.
                - "text": Text of that segment.
    """
    model = _get_model()

    # Whisper transcribe with word-level timestamps disabled for speed
    result = model.transcribe(
        audio_path,
        language=None,       # Auto-detect language
        verbose=False,       # Suppress console output
    )

    # Extract segments with timestamps
    segments = []
    for seg in result.get("segments", []):
        segments.append({
            "start": round(seg["start"], 2),
            "end": round(seg["end"], 2),
            "text": seg["text"].strip(),
        })

    return {
        "text": result["text"].strip(),
        "segments": segments,
    }


def format_timestamp(seconds: float) -> str:
    """
    Convert seconds to HH:MM:SS format for display.

    Args:
        seconds: Time in seconds.

    Returns:
        Formatted timestamp string.
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"
