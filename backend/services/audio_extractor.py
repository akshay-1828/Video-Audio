"""
audio_extractor.py — Extract audio from YouTube URLs or uploaded video files.

Uses yt-dlp for YouTube downloads and ffmpeg (via subprocess) for local
file conversion. All output is saved as WAV files in the temp_audio directory.

Note: Uses subprocess instead of pydub to avoid Python 3.13+ audioop
compatibility issues.
"""

import os
import uuid
import subprocess
import yt_dlp
from config import settings


def _generate_audio_path() -> str:
    """Generate a unique file path for the extracted audio."""
    filename = f"{uuid.uuid4().hex}.wav"
    return os.path.join(settings.AUDIO_DIR, filename)


def extract_from_youtube(url: str) -> str:
    """
    Download audio from a YouTube video and convert to WAV.

    Args:
        url: YouTube video URL (e.g. https://www.youtube.com/watch?v=...)

    Returns:
        Absolute path to the extracted WAV audio file.
    """
    output_path = _generate_audio_path()

    # yt-dlp options: download best audio, convert to WAV via ffmpeg
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_path.replace(".wav", ".%(ext)s"),
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": "192",
            }
        ],
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    return output_path


def extract_from_upload(file_path: str) -> str:
    """
    Convert an uploaded video file to WAV audio using ffmpeg directly.

    Args:
        file_path: Path to the uploaded video file.

    Returns:
        Absolute path to the extracted WAV audio file.
    """
    output_path = _generate_audio_path()

    # Use ffmpeg to extract audio and convert to 16kHz mono WAV
    # (16kHz mono is optimal for Whisper)
    cmd = [
        "ffmpeg",
        "-i", file_path,
        "-vn",                  # No video
        "-acodec", "pcm_s16le", # WAV PCM 16-bit
        "-ar", "16000",         # 16kHz sample rate
        "-ac", "1",             # Mono
        "-y",                   # Overwrite output
        output_path,
    ]

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg failed: {result.stderr}")

    return output_path
