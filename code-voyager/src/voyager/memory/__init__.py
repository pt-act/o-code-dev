"""
Memory Module - SimpleMem: Efficient Lifelong Memory for LLM Agents

Three-stage pipeline based on Semantic Lossless Compression:
1. Semantic Structured Compression: add_dialogue() -> MemoryBuilder -> VectorStore
2. Structured Indexing and Recursive Consolidation: (background evolution)
3. Adaptive Query-Aware Retrieval: retrieve() -> HybridRetriever -> contexts

Exports:
- SimpleMemSystem: Main system class
- Dialogue, MemoryEntry: Core data structures
- MemoryBuilder: Stage 1 compression
- HybridRetriever: Stage 3 retrieval
- VectorStore: Multi-view indexing
"""
from .core import Dialogue, MemoryEntry, MemoryQuery, RetrievalResult
from .core.compressor import MemoryBuilder
from .core.retriever import HybridRetriever
from .database import VectorStore
from .utils import EmbeddingModel, MemoryLLMClient

__all__ = [
    "Dialogue",
    "MemoryEntry",
    "MemoryQuery",
    "RetrievalResult",
    "MemoryBuilder",
    "HybridRetriever",
    "VectorStore",
    "EmbeddingModel",
    "MemoryLLMClient"
]
