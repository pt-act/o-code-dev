"""
Vector Store - Structured Multi-View Indexing Implementation

Paper Reference: Section 3.2 - Structured Indexing
Implements three structured indexing dimensions:
- Semantic Layer: Dense vectors v_k ∈ ℝ^d (embedding-based similarity)
- Lexical Layer: Sparse vectors h_k ∈ ℝ^|V| (keyword matching)
- Symbolic Layer: Metadata R_k = {(key, val)} (structured filtering)
"""
from typing import List, Optional, Dict, Any
from pathlib import Path
import json
import os
from voyager.memory.core import MemoryEntry
from voyager.memory.utils import EmbeddingModel


class VectorStore:
    """
    Structured Multi-View Indexing - Storage and retrieval for Atomic Entries
    
    Paper Reference: Section 3.2 - Structured Indexing
    Implements M(m_k) with three structured layers:
    1. Semantic Layer: Dense embedding vectors for conceptual similarity
    2. Lexical Layer: Sparse keyword vectors for precise term matching
    3. Symbolic Layer: Structured metadata for deterministic filtering
    """
    
    def __init__(
        self,
        db_path: str = ".voyager/memory",
        embedding_model: Optional[EmbeddingModel] = None,
        table_name: str = "memory_entries"
    ):
        """
        Initialize vector store
        
        Args:
            db_path: Path to database directory
            embedding_model: Embedding model for semantic layer
            table_name: Name of the storage table/file
        """
        self.db_path = Path(db_path)
        self.embedding_model = embedding_model or EmbeddingModel()
        self.table_name = table_name
        
        # Ensure directory exists
        self.db_path.mkdir(parents=True, exist_ok=True)
        
        # Storage files
        self.entries_file = self.db_path / f"{table_name}.jsonl"
        self.vectors_file = self.db_path / f"{table_name}_vectors.npy"
        self.index_file = self.db_path / f"{table_name}_index.json"
        
        # In-memory storage
        self.entries: List[MemoryEntry] = []
        self.vectors: Optional[List[List[float]]] = None
        self.vector_index: Dict[str, int] = {}  # entry_id -> index in vectors
        
        # Initialize
        self._load()
    
    def _load(self):
        """Load stored data from disk"""
        # Load entries
        if self.entries_file.exists():
            with open(self.entries_file, 'r') as f:
                for line in f:
                    data = json.loads(line)
                    entry = MemoryEntry.from_dict(data)
                    self.entries.append(entry)
        
        # Load vectors
        if self.vectors_file.exists():
            import numpy as np
            self.vectors = np.load(str(self.vectors_file)).tolist()
        
        # Build index
        for i, entry in enumerate(self.entries):
            self.vector_index[entry.entry_id] = i
    
    def _save(self):
        """Persist data to disk"""
        # Save entries
        with open(self.entries_file, 'w') as f:
            for entry in self.entries:
                f.write(json.dumps(entry.to_dict()) + '\n')
        
        # Save vectors
        if self.vectors:
            import numpy as np
            np.save(str(self.vectors_file), np.array(self.vectors))
        
        # Save index
        with open(self.index_file, 'w') as f:
            json.dump(self.vector_index, f)
    
    def add_entries(self, entries: List[MemoryEntry]):
        """
        Batch add memory entries
        
        Args:
            entries: List of memory entries to add
        """
        if not entries:
            return
        
        # Generate vectors
        restatements = [entry.lossless_restatement for entry in entries]
        new_vectors = self.embedding_model.encode_documents(restatements)
        
        # Add to storage
        start_idx = len(self.entries)
        for i, entry in enumerate(entries):
            self.entries.append(entry)
            self.vector_index[entry.entry_id] = start_idx + i
        
        if self.vectors is None:
            self.vectors = []
        
        # Extend vectors list
        for vec in new_vectors:
            self.vectors.append(vec.tolist())
        
        # Persist
        self._save()
        
        print(f"Added {len(entries)} memory entries (total: {len(self.entries)})")
    
    def semantic_search(
        self,
        query: str,
        top_k: int = 5
    ) -> List[MemoryEntry]:
        """
        Semantic Layer Search - Dense vector similarity
        
        Paper Reference: Section 3.1
        Retrieves based on v_k = E_dense(S_k) where S_k is the lossless restatement
        
        Args:
            query: Search query
            top_k: Maximum number of results
            
        Returns:
            List of relevant MemoryEntry objects
        """
        if not self.entries:
            return []
        
        # Generate query vector
        query_vector = self.embedding_model.encode_single(query, is_query=True)
        
        # Calculate similarities
        similarities = []
        for i, vec in enumerate(self.vectors):
            similarity = self.embedding_model.cosine_similarity(
                query_vector, 
                self.vectors[i]
            )
            similarities.append((i, similarity))
        
        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Return top_k
        results = []
        for idx, sim in similarities[:top_k]:
            results.append(self.entries[idx])
        
        return results
    
    def keyword_search(
        self,
        keywords: List[str],
        top_k: int = 3
    ) -> List[MemoryEntry]:
        """
        Lexical Layer Search - Sparse keyword matching
        
        Paper Reference: Section 3.1
        Retrieves based on h_k = Sparse(S_k) for precise term matching
        
        Args:
            keywords: List of keywords to search
            top_k: Maximum number of results
            
        Returns:
            List of relevant MemoryEntry objects
        """
        if not keywords or not self.entries:
            return []
        
        # Calculate keyword matching scores
        scored_entries = []
        for entry in self.entries:
            score = 0
            entry_text = entry.lossless_restatement.lower()
            entry_keywords = [kw.lower() for kw in entry.keywords]
            
            for kw in keywords:
                kw_lower = kw.lower()
                # Keyword list matching
                if any(kw_lower in ek for ek in entry_keywords):
                    score += 2
                # Text matching
                if kw_lower in entry_text:
                    score += 1
            
            if score > 0:
                scored_entries.append((score, entry))
        
        # Sort by score and return top_k
        scored_entries.sort(reverse=True, key=lambda x: x[0])
        return [entry for _, entry in scored_entries[:top_k]]
    
    def structured_search(
        self,
        persons: Optional[List[str]] = None,
        timestamp_range: Optional[tuple] = None,
        location: Optional[str] = None,
        entities: Optional[List[str]] = None,
        top_k: Optional[int] = None
    ) -> List[MemoryEntry]:
        """
        Symbolic Layer Search - Metadata-based deterministic filtering
        
        Paper Reference: Section 3.1
        Retrieves based on R_k = {(key, val)} for structured constraints
        
        Args:
            persons: Filter by person names
            timestamp_range: Filter by time range (start, end)
            location: Filter by location
            entities: Filter by entities
            top_k: Maximum number of results
            
        Returns:
            List of relevant MemoryEntry objects
        """
        if not any([persons, timestamp_range, location, entities]):
            return []
        
        results = []
        for entry in self.entries:
            matches = True
            
            # Person filter
            if persons:
                if not any(p in entry.persons for p in persons):
                    matches = False
            
            # Location filter
            if location and matches:
                if entry.location is None or location.lower() not in entry.location.lower():
                    matches = False
            
            # Entity filter
            if entities and matches:
                if not any(e in entry.entities for e in entities):
                    matches = False
            
            # Timestamp filter
            if timestamp_range and matches:
                if entry.timestamp:
                    start, end = timestamp_range
                    if not (start <= entry.timestamp <= end):
                        matches = False
                else:
                    matches = False
            
            if matches:
                results.append(entry)
        
        # Apply top_k
        if top_k is not None:
            results = results[:top_k]
        
        return results
    
    def hybrid_search(
        self,
        query: str,
        keywords: Optional[List[str]] = None,
        persons: Optional[List[str]] = None,
        location: Optional[str] = None,
        timestamp_range: Optional[tuple] = None,
        entities: Optional[List[str]] = None,
        semantic_top_k: int = 5,
        keyword_top_k: int = 3,
        structured_top_k: int = 3
    ) -> List[MemoryEntry]:
        """
        Hybrid Search - Combine all three retrieval layers
        
        Paper Reference: Section 3.3 - Hybrid scoring function S(q, m_k)
        Aggregates semantic, lexical, and symbolic signals
        
        Args:
            query: Main search query
            keywords: Additional keywords for lexical search
            persons: Persons for symbolic filter
            location: Location for symbolic filter
            timestamp_range: Time range for symbolic filter
            entities: Entities for symbolic filter
            semantic_top_k: Top k for semantic layer
            keyword_top_k: Top k for lexical layer
            structured_top_k: Top k for symbolic layer
            
        Returns:
            Merged list of MemoryEntry from all layers
        """
        results = {}
        
        # Semantic search
        semantic_results = self.semantic_search(query, top_k=semantic_top_k)
        for rank, entry in enumerate(semantic_results):
            results[entry.entry_id] = {
                'entry': entry,
                'score': 1.0 - (rank * 0.1),  # Higher score for higher rank
                'sources': ['semantic']
            }
        
        # Keyword search
        if keywords:
            keyword_results = self.keyword_search(keywords, top_k=keyword_top_k)
            for rank, entry in enumerate(keyword_results):
                if entry.entry_id in results:
                    results[entry.entry_id]['score'] += 0.5
                    results[entry.entry_id]['sources'].append('keyword')
                else:
                    results[entry.entry_id] = {
                        'entry': entry,
                        'score': 0.5 - (rank * 0.05),
                        'sources': ['keyword']
                    }
        
        # Structured search
        if any([persons, location, entities, timestamp_range]):
            structured_results = self.structured_search(
                persons=persons,
                location=location,
                entities=entities,
                timestamp_range=timestamp_range,
                top_k=structured_top_k
            )
            for rank, entry in enumerate(structured_results):
                if entry.entry_id in results:
                    results[entry.entry_id]['score'] += 0.3
                    results[entry.entry_id]['sources'].append('structured')
                else:
                    results[entry.entry_id] = {
                        'entry': entry,
                        'score': 0.3 - (rank * 0.03),
                        'sources': ['structured']
                    }
        
        # Sort by combined score
        sorted_results = sorted(
            results.values(),
            key=lambda x: x['score'],
            reverse=True
        )
        
        return [r['entry'] for r in sorted_results]
    
    def get_all_entries(self) -> List[MemoryEntry]:
        """Get all memory entries"""
        return self.entries.copy()
    
    def count_entries(self) -> int:
        """Get count of stored entries"""
        return len(self.entries)
    
    def clear(self):
        """Clear all stored data"""
        self.entries = []
        self.vectors = []
        self.vector_index = {}
        
        # Remove files
        for f in [self.entries_file, self.vectors_file, self.index_file]:
            if f.exists():
                f.unlink()
        
        print("Vector store cleared")
