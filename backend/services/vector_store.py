"""
vector_store.py — FAISS-based vector store for transcript chunks.

Uses sentence-transformers to create embeddings and FAISS for
efficient similarity search (RAG retrieval).
"""

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from config import settings

# Load the embedding model once at module level
_embedder = None


def _get_embedder():
    """Lazy-load the sentence-transformer model."""
    global _embedder
    if _embedder is None:
        print(f"[VectorStore] Loading embedding model: {settings.EMBEDDING_MODEL}")
        _embedder = SentenceTransformer(settings.EMBEDDING_MODEL)
        print("[VectorStore] Embedding model loaded.")
    return _embedder


class VectorStore:
    """
    In-memory FAISS vector store for a single video's transcript chunks.

    Usage:
        store = VectorStore()
        store.add_chunks(chunks)            # Index the chunks
        results = store.search("query", k=5) # Find relevant chunks
    """

    def __init__(self):
        self.index = None       # FAISS index
        self.chunks = []        # Original chunk dicts (for retrieval)
        self.dimension = None   # Embedding dimension

    def add_chunks(self, chunks: list):
        """
        Embed and index a list of transcript chunks.

        Args:
            chunks: List of chunk dicts with at least a "text" key.
        """
        if not chunks:
            return

        self.chunks = chunks
        embedder = _get_embedder()

        # Create embeddings for all chunk texts
        texts = [c["text"] for c in chunks]
        embeddings = embedder.encode(texts, show_progress_bar=False)
        embeddings = np.array(embeddings, dtype="float32")

        # Build a FAISS L2 index
        self.dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(self.dimension)
        self.index.add(embeddings)

        print(f"[VectorStore] Indexed {len(chunks)} chunks (dim={self.dimension}).")

    def search(self, query: str, k: int = None) -> list:
        """
        Search for the most relevant chunks given a query.

        Args:
            query: The search query text.
            k: Number of results to return (default from settings).

        Returns:
            List of chunk dicts sorted by relevance (most relevant first).
            Each dict includes the original chunk fields plus a "score" key.
        """
        if k is None:
            k = settings.TOP_K_RESULTS

        if self.index is None or self.index.ntotal == 0:
            return []

        # Don't request more results than we have
        k = min(k, self.index.ntotal)

        embedder = _get_embedder()
        query_embedding = embedder.encode([query])
        query_embedding = np.array(query_embedding, dtype="float32")

        # FAISS search returns distances and indices
        distances, indices = self.index.search(query_embedding, k)

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.chunks):
                chunk = self.chunks[idx].copy()
                chunk["score"] = float(dist)
                results.append(chunk)

        return results

    def search_text(self, query: str) -> list:
        """
        Full-text search within transcript chunks (case-insensitive).

        Args:
            query: Text to search for.

        Returns:
            List of chunk dicts that contain the query text.
        """
        query_lower = query.lower()
        results = []

        for chunk in self.chunks:
            if query_lower in chunk["text"].lower():
                results.append(chunk)

        return results
