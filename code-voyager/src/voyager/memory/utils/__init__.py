"""
Memory Utils Module - Utility functions for memory operations

Exports:
- EmbeddingModel: Semantic similarity encoding
- MemoryLLMClient: LLM operations wrapper
"""
from .embedding import EmbeddingModel
from .llm import MemoryLLMClient

__all__ = [
    "EmbeddingModel",
    "MemoryLLMClient"
]
