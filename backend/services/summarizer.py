"""
summarizer.py — Generate structured notes using Groq API (Llama 3).

Contains the prompt engineering for structured output (JSON) and
the RAG-based chat function for asking questions about the video.
"""

import json
from groq import Groq
from config import settings

# Groq client (initialized once)
_client = Groq(api_key=settings.GROQ_API_KEY)


def _chat(prompt: str) -> str:
    """Send a prompt to Groq and return the text response."""
    response = _client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=4096,
    )
    return response.choices[0].message.content.strip()


# ─────────────────────────────────────────────
# PROMPT ENGINEERING — Structured Notes Prompt
# ─────────────────────────────────────────────

NOTES_PROMPT = """You are an expert note-taking assistant. Analyze the following video transcript and produce comprehensive, well-organized notes.

TRANSCRIPT:
{transcript}

INSTRUCTIONS:
1. Write a clear, concise **summary** (2-4 paragraphs) of what the video covers.
2. Extract **key points** — the most important ideas, facts, or arguments. Each key point should be a single clear sentence.
3. Identify **important timestamps** — moments where significant topics are introduced, key statements are made, or transitions happen. For each timestamp, provide the time and a brief description.
4. Extract **action items** — any tasks, recommendations, steps, or calls-to-action mentioned. Each should be actionable and specific.

You MUST respond with ONLY valid JSON in the following format (no markdown, no code fences, no extra text):
{{
  "summary": "A comprehensive summary of the video...",
  "key_points": [
    "First key point...",
    "Second key point...",
    "Third key point..."
  ],
  "timestamps": [
    {{"time": "00:00", "description": "Introduction and overview"}},
    {{"time": "02:15", "description": "Main topic begins"}}
  ],
  "action_items": [
    "First action item...",
    "Second action item..."
  ]
}}

If there are no action items, return an empty list. Always return valid JSON.
"""


CHAT_PROMPT = """You are a helpful AI assistant that answers questions about a video based on its transcript.

Use the following relevant transcript excerpts to answer the user's question.
If the answer is not found in the excerpts, say so honestly.

RELEVANT TRANSCRIPT EXCERPTS:
{context}

USER QUESTION:
{question}

Provide a clear, helpful answer based on the transcript context. If you reference specific parts, mention the approximate timestamp.
"""


def generate_notes(transcript: str, segments: list = None) -> dict:
    """
    Generate structured notes from a transcript using Groq (Llama 3).

    Args:
        transcript: Full transcript text.
        segments: Optional list of segments with timestamps (used to enrich the prompt).

    Returns:
        Dictionary with keys: summary, key_points, timestamps, action_items.
    """
    # If segments are provided, include timestamps in the transcript for better context
    if segments:
        enriched = []
        for seg in segments:
            time_str = _format_time(seg["start"])
            enriched.append(f"[{time_str}] {seg['text']}")
        transcript_with_times = "\n".join(enriched)
    else:
        transcript_with_times = transcript

    # Build the prompt
    prompt = NOTES_PROMPT.format(transcript=transcript_with_times)

    # Call Groq
    response_text = _chat(prompt)

    # Parse the JSON response
    try:
        # Clean up response: strip markdown code fences if present
        if response_text.startswith("```"):
            lines = response_text.split("\n")
            lines = [l for l in lines if not l.strip().startswith("```")]
            response_text = "\n".join(lines)

        notes = json.loads(response_text)
    except json.JSONDecodeError:
        # Fallback: return raw text as summary
        notes = {
            "summary": response_text,
            "key_points": [],
            "timestamps": [],
            "action_items": [],
        }

    # Ensure all expected keys exist
    notes.setdefault("summary", "")
    notes.setdefault("key_points", [])
    notes.setdefault("timestamps", [])
    notes.setdefault("action_items", [])

    return notes


def chat_with_video(question: str, context_chunks: list) -> str:
    """
    Answer a user's question about the video using RAG context.

    Args:
        question: The user's question.
        context_chunks: List of relevant chunk dicts with "text", "start_time", "end_time".

    Returns:
        The AI's answer as a string.
    """
    # Build context from retrieved chunks
    context_parts = []
    for chunk in context_chunks:
        start = _format_time(chunk.get("start_time", 0))
        end = _format_time(chunk.get("end_time", 0))
        context_parts.append(f"[{start} - {end}] {chunk['text']}")

    context = "\n\n".join(context_parts)
    prompt = CHAT_PROMPT.format(context=context, question=question)

    return _chat(prompt)


def _format_time(seconds: float) -> str:
    """Convert seconds to MM:SS or HH:MM:SS."""
    seconds = float(seconds)
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"
