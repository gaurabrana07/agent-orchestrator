"""Semantic cache using sentence-transformer embeddings.

Caches LLM responses keyed by query embedding similarity.
If a new query is semantically similar (cosine > threshold) to a cached one,
returns the cached response — saving ~3,500 tokens per hit.
"""

import time
import numpy as np
import structlog
from sentence_transformers import SentenceTransformer
from app.config import get_settings

logger = structlog.get_logger()

_model: SentenceTransformer | None = None
_cache: list[dict] = []  # [{embedding: np.array, query: str, response: dict, tokens_saved: int}]
_stats = {"hits": 0, "misses": 0, "total_tokens_saved": 0}


def _get_model() -> SentenceTransformer:
    """Lazy-load the sentence transformer model."""
    global _model
    if _model is None:
        logger.info("loading_embedding_model", model="all-MiniLM-L6-v2")
        _model = SentenceTransformer("all-MiniLM-L6-v2")
        logger.info("embedding_model_loaded")
    return _model


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Compute cosine similarity between two vectors."""
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


def lookup(query: str) -> dict | None:
    """Check if a semantically similar query exists in cache.

    Args:
        query: The user query to check

    Returns:
        Cached response dict if hit, None if miss
    """
    settings = get_settings()
    if not settings.cache_enabled or not _cache:
        return None

    model = _get_model()
    query_embedding = model.encode(query, normalize_embeddings=True)

    best_score = 0.0
    best_entry = None

    for entry in _cache:
        score = _cosine_similarity(query_embedding, entry["embedding"])
        if score > best_score:
            best_score = score
            best_entry = entry

    if best_score >= settings.cache_similarity_threshold and best_entry:
        _stats["hits"] += 1
        _stats["total_tokens_saved"] += best_entry.get("tokens_saved", 3500)

        logger.info(
            "cache_hit",
            query=query[:80],
            cached_query=best_entry["query"][:80],
            similarity=round(best_score, 4),
            tokens_saved=best_entry.get("tokens_saved", 3500),
        )

        return best_entry["response"]

    _stats["misses"] += 1
    logger.info("cache_miss", query=query[:80], best_similarity=round(best_score, 4))
    return None


def store(query: str, response: dict, estimated_tokens: int = 3500) -> None:
    """Store a query-response pair in the semantic cache.

    Args:
        query: The original user query
        response: The full response dict to cache
        estimated_tokens: Estimated tokens this response used (for savings tracking)
    """
    settings = get_settings()
    if not settings.cache_enabled:
        return

    model = _get_model()
    embedding = model.encode(query, normalize_embeddings=True)

    _cache.append({
        "embedding": embedding,
        "query": query,
        "response": response,
        "tokens_saved": estimated_tokens,
        "timestamp": time.time(),
    })

    # Keep cache bounded (LRU-style, max 100 entries)
    if len(_cache) > 100:
        _cache.pop(0)

    logger.info("cache_stored", query=query[:80], cache_size=len(_cache))


def get_stats() -> dict:
    """Return cache statistics."""
    total = _stats["hits"] + _stats["misses"]
    hit_rate = _stats["hits"] / total if total > 0 else 0.0
    return {
        "hits": _stats["hits"],
        "misses": _stats["misses"],
        "hit_rate": round(hit_rate, 3),
        "total_tokens_saved": _stats["total_tokens_saved"],
        "cache_size": len(_cache),
    }


def clear() -> None:
    """Clear the cache and reset stats."""
    global _cache, _stats
    _cache = []
    _stats = {"hits": 0, "misses": 0, "total_tokens_saved": 0}
    logger.info("cache_cleared")
