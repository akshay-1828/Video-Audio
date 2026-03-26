"""
chunker.py — Split transcripts into overlapping text chunks.

Each chunk carries its timestamp range so we can trace notes
back to specific moments in the video.
"""

from config import settings


def chunk_transcript(segments: list, chunk_size: int = None, overlap: int = None) -> list:
    """
    Split transcript segments into overlapping text chunks.

    The chunking is word-based: we accumulate words from consecutive
    segments until we reach `chunk_size` words, then start a new chunk
    with `overlap` words carried over from the previous one.

    Args:
        segments: List of segment dicts from the transcriber, each with
                  "start", "end", and "text" keys.
        chunk_size: Maximum number of words per chunk (default from settings).
        overlap: Number of overlapping words between chunks (default from settings).

    Returns:
        List of chunk dicts, each with:
            - "text": The chunk text.
            - "start_time": Start timestamp (seconds) of the first segment in the chunk.
            - "end_time": End timestamp (seconds) of the last segment in the chunk.
            - "chunk_index": Zero-based index of the chunk.
    """
    if chunk_size is None:
        chunk_size = settings.CHUNK_SIZE
    if overlap is None:
        overlap = settings.CHUNK_OVERLAP

    if not segments:
        return []

    # Flatten all segments into a list of (word, segment_start, segment_end)
    word_entries = []
    for seg in segments:
        words = seg["text"].split()
        for word in words:
            word_entries.append({
                "word": word,
                "start": seg["start"],
                "end": seg["end"],
            })

    chunks = []
    i = 0

    while i < len(word_entries):
        # Determine the slice for this chunk
        end_idx = min(i + chunk_size, len(word_entries))
        chunk_words = word_entries[i:end_idx]

        # Build the chunk text
        text = " ".join(w["word"] for w in chunk_words)
        start_time = chunk_words[0]["start"]
        end_time = chunk_words[-1]["end"]

        chunks.append({
            "text": text,
            "start_time": start_time,
            "end_time": end_time,
            "chunk_index": len(chunks),
        })

        # Advance by (chunk_size - overlap) words
        i += max(chunk_size - overlap, 1)

    return chunks
