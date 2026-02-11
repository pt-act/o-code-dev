"""
Memory Builder - Stage 1: Semantic Structured Compression

Paper Reference: Section 3.1 - Semantic Structured Compression

Implements:
- Entropy-based filtering: Φ_gate (conceptual - filters low-density dialogue)
- De-linearization transformation: F_θ (converts dialogue to atomic entries)
- Generates self-contained Atomic Entries {m_k} via coreference resolution and temporal anchoring
"""
from typing import List, Optional
from voyager.memory.core import Dialogue, MemoryEntry
from voyager.memory.database import VectorStore
from voyager.memory.utils import MemoryLLMClient


class MemoryBuilder:
    """
    Memory Builder - Stage 1: Semantic Structured Compression
    
    Paper Reference: Section 3.1 - Semantic Structured Compression
    
    Core Functions:
    1. Entropy-based filtering (implicit via window processing)
    2. De-linearization transformation F_θ: Dialogue → Atomic Entries
    3. Coreference resolution Φ_coref (no pronouns)
    4. Temporal anchoring Φ_time (absolute timestamps)
    5. Generate self-contained Atomic Entries {m_k}
    """
    
    def __init__(
        self,
        vector_store: VectorStore,
        llm_client: Optional[MemoryLLMClient] = None,
        window_size: int = 5
    ):
        """
        Initialize Memory Builder
        
        Args:
            vector_store: Vector store for persisting memory entries
            llm_client: LLM client for memory generation
            window_size: Number of dialogues to process at once
        """
        self.vector_store = vector_store
        self.llm_client = llm_client or MemoryLLMClient()
        self.window_size = window_size
        
        # Dialogue buffer
        self.dialogue_buffer: List[Dialogue] = []
        self.processed_count = 0
        
        # Previous window entries (for context)
        self.previous_entries: List[MemoryEntry] = []
    
    def add_dialogue(
        self,
        speaker: str,
        content: str,
        timestamp: Optional[str] = None,
        auto_process: bool = True
    ):
        """
        Add a single dialogue to the buffer
        
        Args:
            speaker: Speaker name
            content: Dialogue content
            timestamp: ISO 8601 timestamp
            auto_process: Whether to auto-process when window is full
        """
        dialogue_id = self.processed_count + len(self.dialogue_buffer) + 1
        dialogue = Dialogue(
            dialogue_id=dialogue_id,
            speaker=speaker,
            content=content,
            timestamp=timestamp
        )
        self.dialogue_buffer.append(dialogue)
        
        # Auto process
        if auto_process and len(self.dialogue_buffer) >= self.window_size:
            self.process_window()
    
    def add_dialogues(self, dialogues: List[Dialogue], auto_process: bool = True):
        """
        Batch add dialogues
        
        Args:
            dialogues: List of Dialogue objects
            auto_process: Whether to auto-process
        """
        for dialogue in dialogues:
            self.dialogue_buffer.append(dialogue)
        
        # Process complete windows
        if auto_process:
            while len(self.dialogue_buffer) >= self.window_size:
                self.process_window()
    
    def process_window(self):
        """
        Process current window dialogues - Core logic
        """
        if not self.dialogue_buffer:
            return
        
        # Extract window
        window = self.dialogue_buffer[:self.window_size]
        self.dialogue_buffer = self.dialogue_buffer[self.window_size:]
        
        print(f"\n[MemoryBuilder] Processing window: {len(window)} dialogues (processed {self.processed_count} so far)")
        
        # Generate memory entries
        entries = self._generate_memory_entries(window)
        
        # Store to database
        if entries:
            self.vector_store.add_entries(entries)
            self.previous_entries = entries[-3:]  # Keep last 3 for context
            self.processed_count += len(window)
        
        print(f"[MemoryBuilder] Generated {len(entries)} memory entries")
    
    def process_remaining(self):
        """Process remaining dialogues in buffer"""
        if self.dialogue_buffer:
            print(f"\n[MemoryBuilder] Processing remaining dialogues: {len(self.dialogue_buffer)}")
            entries = self._generate_memory_entries(self.dialogue_buffer)
            if entries:
                self.vector_store.add_entries(entries)
                self.processed_count += len(self.dialogue_buffer)
            self.dialogue_buffer = []
            print(f"[MemoryBuilder] Generated {len(entries)} memory entries")
    
    def _generate_memory_entries(self, dialogues: List[Dialogue]) -> List[MemoryEntry]:
        """
        De-linearization Transformation F_θ: W_t → {m_k}
        
        Paper Reference: Section 3.1 - Eq. (3)
        Applies composite transformation: F_θ = Φ_time ∘ Φ_coref ∘ Φ_extract
        
        Args:
            dialogues: List of dialogues to process
            
        Returns:
            List of atomic MemoryEntry objects
        """
        # Build dialogue data for LLM
        dialogue_data = [d.to_dict() for d in dialogues]
        
        # Build context from previous entries
        context = ""
        if self.previous_entries:
            context = "\n[Previous Window Memory Entries (for reference to avoid duplication)]\n"
            for entry in self.previous_entries:
                context += f"- {entry.lossless_restatement}\n"
        
        # Generate memory entries using LLM
        entry_dicts = self.llm_client.generate_memory_entries(dialogue_data, context)
        
        # Convert to MemoryEntry objects
        entries = []
        for item in entry_dicts:
            try:
                entry = MemoryEntry(
                    lossless_restatement=item["lossless_restatement"],
                    keywords=item.get("keywords", []),
                    timestamp=item.get("timestamp"),
                    location=item.get("location"),
                    persons=item.get("persons", []),
                    entities=item.get("entities", []),
                    topic=item.get("topic")
                )
                entries.append(entry)
            except (KeyError, TypeError) as e:
                print(f"[MemoryBuilder] Warning: Failed to parse entry: {e}")
                continue
        
        return entries
    
    def get_stats(self) -> dict:
        """
        Get builder statistics
        
        Returns:
            Dictionary with builder statistics
        """
        return {
            "processed_count": self.processed_count,
            "buffered_count": len(self.dialogue_buffer),
            "total_entries": self.vector_store.count_entries()
        }
