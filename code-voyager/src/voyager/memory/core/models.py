"""
Atomic Memory Entry Models - Core data structures for SimpleMem

Implements self-contained atomic facts with resolved coreferences and temporal anchoring.
Each MemoryEntry represents a lossless, unambiguous piece of information extracted from dialogues.
"""
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
import uuid


@dataclass
class Dialogue:
    """
    Raw dialogue input from conversations.
    
    Attributes:
        dialogue_id: Unique identifier for this dialogue
        speaker: Name/ID of the person who spoke
        content: The actual content of what was said
        timestamp: When this dialogue occurred (ISO 8601 format)
    """
    dialogue_id: int
    speaker: str
    content: str
    timestamp: Optional[str] = None
    
    def __str__(self) -> str:
        ts = f"[{self.timestamp}] " if self.timestamp else ""
        return f"{ts}{self.speaker}: {self.content}"
    
    def to_dict(self) -> dict:
        return {
            "dialogue_id": self.dialogue_id,
            "speaker": self.speaker,
            "content": self.content,
            "timestamp": self.timestamp
        }


@dataclass
class MemoryEntry:
    """
    Atomic Memory Entry - Core data structure for SimpleMem
    
    Paper Reference: Section 3.1 - Atomic Entries {m_k}
    
    Each entry represents a self-contained, unambiguous fact with:
    - lossless_restatement: Complete, independent sentence (no pronouns, absolute time)
    - keywords: Core keywords for lexical retrieval
    - timestamp: Absolute temporal anchor
    - location: Spatial context
    - persons: All person entities mentioned
    - entities: Non-person entities (companies, products, etc.)
    - topic: Thematic categorization
    
    The key innovation is "write-time disambiguation" - coreferences are resolved
    and temporal expressions are anchored when entries are created, eliminating
    downstream reasoning overhead.
    """
    lossless_restatement: str
    keywords: List[str] = field(default_factory=list)
    timestamp: Optional[str] = None
    location: Optional[str] = None
    persons: List[str] = field(default_factory=list)
    entities: List[str] = field(default_factory=list)
    topic: Optional[str] = None
    entry_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    def to_dict(self) -> dict:
        return {
            "entry_id": self.entry_id,
            "lossless_restatement": self.lossless_restatement,
            "keywords": self.keywords,
            "timestamp": self.timestamp,
            "location": self.location,
            "persons": self.persons,
            "entities": self.entities,
            "topic": self.topic
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "MemoryEntry":
        return cls(
            entry_id=data.get("entry_id", str(uuid.uuid4())),
            lossless_restatement=data["lossless_restatement"],
            keywords=data.get("keywords", []),
            timestamp=data.get("timestamp"),
            location=data.get("location"),
            persons=data.get("persons", []),
            entities=data.get("entities", []),
            topic=data.get("topic")
        )
    
    def format_for_context(self, include_metadata: bool = True) -> str:
        """
        Format entry for use as context in LLM prompts.
        
        Args:
            include_metadata: Whether to include metadata (keywords, topic, etc.)
        
        Returns:
            Formatted string representation
        """
        parts = [f"- {self.lossless_restatement}"]
        
        if include_metadata:
            if self.timestamp:
                parts.append(f"  Time: {self.timestamp}")
            if self.location:
                parts.append(f"  Location: {self.location}")
            if self.persons:
                parts.append(f"  Persons: {', '.join(self.persons)}")
            if self.topic:
                parts.append(f"  Topic: {self.topic}")
        
        return "\n".join(parts)
    
    def __repr__(self) -> str:
        return f"MemoryEntry(id={self.entry_id[:8]}..., topic={self.topic})"


@dataclass  
class MemoryQuery:
    """
    Query structure for memory retrieval.
    
    Attributes:
        query: The natural language query
        required_info: Types of information needed
        complexity: Estimated query complexity (0-1)
        persons: Person entities to filter by
        location: Location to filter by
        timestamp_range: Time range to filter by
        entities: Entities to filter by
    """
    query: str
    required_info: List[str] = field(default_factory=list)
    complexity: float = 0.5
    persons: List[str] = field(default_factory=list)
    location: Optional[str] = None
    timestamp_range: Optional[tuple] = None
    entities: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "query": self.query,
            "required_info": self.required_info,
            "complexity": self.complexity,
            "persons": self.persons,
            "location": self.location,
            "timestamp_range": self.timestamp_range,
            "entities": self.entities
        }


@dataclass
class RetrievalResult:
    """
    Result from memory retrieval operation.
    
    Attributes:
        entries: Retrieved memory entries
        total_tokens: Token count for retrieved context
        retrieval_time: Time taken for retrieval (seconds)
        coverage_percentage: Estimated information coverage (0-100)
    """
    entries: List[MemoryEntry]
    total_tokens: int = 0
    retrieval_time: float = 0.0
    coverage_percentage: float = 0.0
    
    def to_dict(self) -> dict:
        return {
            "entries": [e.to_dict() for e in self.entries],
            "total_tokens": self.total_tokens,
            "retrieval_time": self.retrieval_time,
            "coverage_percentage": self.coverage_percentage
        }
