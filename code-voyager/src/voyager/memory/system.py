"""
SimpleMem System - Main integration class

Three-stage pipeline based on Semantic Lossless Compression:
1. Semantic Structured Compression: add_dialogue() -> MemoryBuilder -> VectorStore
2. Structured Indexing and Recursive Consolidation: (background evolution - future work)
3. Adaptive Query-Aware Retrieval: retrieve() -> HybridRetriever -> contexts
"""
from typing import List, Optional
from voyager.memory.core import Dialogue, MemoryEntry, RetrievalResult
from voyager.memory.core.compressor import MemoryBuilder
from voyager.memory.core.retriever import HybridRetriever
from voyager.memory.database import VectorStore
from voyager.memory.utils import EmbeddingModel, MemoryLLMClient


class SimpleMemSystem:
    """
    SimpleMem Main System
    
    Three-stage pipeline based on Semantic Lossless Compression:
    1. Semantic Structured Compression: add_dialogue() -> MemoryBuilder -> VectorStore
    2. Structured Indexing and Recursive Consolidation: (background evolution - future work)
    3. Adaptive Query-Aware Retrieval: retrieve() -> HybridRetriever -> RetrievalResult
    """
    
    def __init__(
        self,
        db_path: str = ".voyager/memory",
        table_name: str = "memory_entries",
        clear_db: bool = False,
        window_size: int = 5,
        base_top_k: int = 5,
        enable_planning: bool = True,
        enable_reflection: bool = True,
        max_reflection_rounds: int = 2,
        embedding_model: str = "text-embedding-3-small",
        embedding_dimension: int = 1024
    ):
        """
        Initialize SimpleMem System
        
        Args:
            db_path: Database path for vector store
            table_name: Table name for storage
            clear_db: Whether to clear existing database
            window_size: Dialogue window size for memory building
            base_top_k: Base retrieval depth
            enable_planning: Enable multi-query planning
            enable_reflection: Enable reflection-based retrieval
            max_reflection_rounds: Maximum reflection iterations
            embedding_model: Embedding model name
            embedding_dimension: Embedding dimension
        """
        print("=" * 60)
        print("Initializing SimpleMem System")
        print("=" * 60)
        
        # Initialize embedding model
        self.embedding_model = EmbeddingModel(
            model_name=embedding_model,
            dimension=embedding_dimension
        )
        
        # Initialize vector store
        self.vector_store = VectorStore(
            db_path=db_path,
            embedding_model=self.embedding_model,
            table_name=table_name
        )
        
        if clear_db:
            print("\nClearing existing database...")
            self.vector_store.clear()
        
        # Initialize LLM client
        self.llm_client = MemoryLLMClient()
        
        # Initialize memory builder
        self.memory_builder = MemoryBuilder(
            vector_store=self.vector_store,
            llm_client=self.llm_client,
            window_size=window_size
        )
        
        # Initialize hybrid retriever
        self.hybrid_retriever = HybridRetriever(
            vector_store=self.vector_store,
            llm_client=self.llm_client,
            base_top_k=base_top_k,
            enable_planning=enable_planning,
            enable_reflection=enable_reflection,
            max_reflection_rounds=max_reflection_rounds
        )
        
        print("\nSystem initialization complete!")
        print("=" * 60)
    
    def add_dialogue(
        self,
        speaker: str,
        content: str,
        timestamp: Optional[str] = None
    ):
        """
        Add a single dialogue to memory
        
        Args:
            speaker: Speaker name
            content: Dialogue content
            timestamp: ISO 8601 timestamp
        """
        self.memory_builder.add_dialogue(speaker, content, timestamp)
    
    def add_dialogues(self, dialogues: List[Dialogue]):
        """
        Batch add dialogues
        
        Args:
            dialogues: List of Dialogue objects
        """
        self.memory_builder.add_dialogues(dialogues)
    
    def finalize(self):
        """
        Finalize dialogue input, process any remaining buffer
        """
        self.memory_builder.process_remaining()
    
    def retrieve(self, query: str) -> RetrievalResult:
        """
        Retrieve relevant memories for a query
        
        Args:
            query: Search query
            
        Returns:
            RetrievalResult with entries and metadata
        """
        print("\n" + "=" * 60)
        print(f"Query: {query}")
        print("=" * 60)
        
        # Execute hybrid retrieval
        result = self.hybrid_retriever.retrieve(query)
        
        print(f"\nRetrieved {len(result.entries)} memory entries")
        print(f"Tokens: {result.total_tokens}, Time: {result.retrieval_time:.2f}s")
        print("=" * 60 + "\n")
        
        return result
    
    def get_all_memories(self) -> List[MemoryEntry]:
        """Get all memory entries"""
        return self.vector_store.get_all_entries()
    
    def print_memories(self):
        """Print all memory entries (for debugging)"""
        memories = self.get_all_memories()
        print("\n" + "=" * 60)
        print(f"All Memory Entries ({len(memories)} total)")
        print("=" * 60)
        
        for i, memory in enumerate(memories, 1):
            print(f"\n[Entry {i}]")
            print(f"ID: {memory.entry_id[:8]}...")
            print(f"Restatement: {memory.lossless_restatement}")
            if memory.timestamp:
                print(f"Time: {memory.timestamp}")
            if memory.location:
                print(f"Location: {memory.location}")
            if memory.persons:
                print(f"Persons: {', '.join(memory.persons)}")
            if memory.entities:
                print(f"Entities: {', '.join(memory.entities)}")
            if memory.topic:
                print(f"Topic: {memory.topic}")
            if memory.keywords:
                print(f"Keywords: {', '.join(memory.keywords)}")
        
        print("\n" + "=" * 60)
    
    def get_stats(self) -> dict:
        """
        Get system statistics
        
        Returns:
            Dictionary with system stats
        """
        return {
            "total_entries": self.vector_store.count_entries(),
            "builder_stats": self.memory_builder.get_stats()
        }
    
    def clear(self):
        """Clear all stored memories"""
        self.vector_store.clear()
        print("Memory cleared")


def create_system(
    db_path: str = ".voyager/memory",
    clear_db: bool = False,
    window_size: int = 5,
    base_top_k: int = 5,
    enable_planning: bool = True,
    enable_reflection: bool = True,
    max_reflection_rounds: int = 2
) -> SimpleMemSystem:
    """
    Create SimpleMem system instance
    
    Args:
        db_path: Database path
        clear_db: Clear existing database
        window_size: Dialogue window size
        base_top_k: Base retrieval depth
        enable_planning: Enable multi-query planning
        enable_reflection: Enable reflection
        max_reflection_rounds: Maximum reflection iterations
        
    Returns:
        SimpleMemSystem instance
    """
    return SimpleMemSystem(
        db_path=db_path,
        clear_db=clear_db,
        window_size=window_size,
        base_top_k=base_top_k,
        enable_planning=enable_planning,
        enable_reflection=enable_reflection,
        max_reflection_rounds=max_reflection_rounds
    )
