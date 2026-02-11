"""
Memory Core Module - Atomic memory structures and operations

Exports:
- Dialogue: Raw dialogue input
- MemoryEntry: Atomic memory entries with lossless compression
- MemoryQuery: Query structure for retrieval
- RetrievalResult: Result from memory retrieval
"""
from .models import Dialogue, MemoryEntry, MemoryQuery, RetrievalResult

__all__ = [
    "Dialogue",
    "MemoryEntry", 
    "MemoryQuery",
    "RetrievalResult"
]
