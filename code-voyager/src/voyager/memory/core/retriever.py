"""
Hybrid Retriever - Stage 3: Adaptive Query-Aware Retrieval with Pruning

Paper Reference: Section 3.3 - Adaptive Query-Aware Retrieval with Pruning

Implements:
- Hybrid scoring function S(q, m_k) aggregating semantic, lexical, and symbolic signals
- Query Complexity estimation C_q for adaptive retrieval depth
- Dynamic retrieval depth k_dyn = k_base · (1 + δ · C_q)
- Complexity-Aware Pruning to minimize token usage while maximizing accuracy
"""
from typing import List, Optional, Dict, Any
from voyager.memory.core import MemoryEntry, RetrievalResult
from voyager.memory.database import VectorStore
from voyager.memory.utils import MemoryLLMClient


class HybridRetriever:
    """
    Hybrid Retriever - Stage 3: Adaptive Query-Aware Retrieval with Pruning
    
    Paper Reference: Section 3.3 - Adaptive Query-Aware Retrieval with Pruning
    
    Core Components:
    1. Query-aware retrieval across three structured layers:
       - Semantic Layer: Dense vector similarity
       - Lexical Layer: Sparse keyword matching (BM25)
       - Symbolic Layer: Metadata filtering
    2. Hybrid Scoring Function S(q, m_k): aggregates multi-layer signals
    3. Complexity-Aware Pruning: dynamic depth based on C_q
    4. Planning-based multi-query decomposition for comprehensive retrieval
    """
    
    def __init__(
        self,
        vector_store: VectorStore,
        llm_client: Optional[MemoryLLMClient] = None,
        base_top_k: int = 5,
        complexity_factor: float = 2.0,
        enable_planning: bool = True,
        enable_reflection: bool = True,
        max_reflection_rounds: int = 2
    ):
        """
        Initialize Hybrid Retriever
        
        Args:
            vector_store: Vector store for retrieval
            llm_client: LLM client for query analysis
            base_top_k: Base number of results to retrieve
            complexity_factor: Multiplier for high-complexity queries
            enable_planning: Enable multi-query planning
            enable_reflection: Enable reflection-based additional retrieval
            max_reflection_rounds: Maximum reflection iterations
        """
        self.vector_store = vector_store
        self.llm_client = llm_client or MemoryLLMClient()
        self.base_top_k = base_top_k
        self.complexity_factor = complexity_factor
        self.enable_planning = enable_planning
        self.enable_reflection = enable_reflection
        self.max_reflection_rounds = max_reflection_rounds
    
    def retrieve(
        self,
        query: str,
        enable_reflection: Optional[bool] = None
    ) -> RetrievalResult:
        """
        Execute retrieval with planning and optional reflection
        
        Paper Reference: Section 3.3 - Dynamic retrieval depth k_dyn
        
        Args:
            query: Search query
            enable_reflection: Override global reflection setting
            
        Returns:
            RetrievalResult with entries and metadata
        """
        import time
        start_time = time.time()
        
        # Estimate query complexity
        complexity = self.llm_client.estimate_query_complexity(query)
        
        # Calculate dynamic retrieval depth
        # k_dyn = k_base · (1 + δ · C_q)
        dynamic_top_k = int(self.base_top_k * (1 + (self.complexity_factor - 1) * complexity))
        
        print(f"\n[Retriever] Query: {query}")
        print(f"[Retriever] Complexity: {complexity:.2f}, Dynamic top_k: {dynamic_top_k}")
        
        # Analyze query for structured filters
        query_analysis = self.llm_client.analyze_query(query)
        
        # Execute hybrid search
        entries = self.vector_store.hybrid_search(
            query=query,
            keywords=query_analysis.get("keywords", []),
            persons=query_analysis.get("persons", []),
            location=query_analysis.get("location"),
            entities=query_analysis.get("entities", []),
            semantic_top_k=dynamic_top_k,
            keyword_top_k=int(dynamic_top_k * 0.6),
            structured_top_k=int(dynamic_top_k * 0.4)
        )
        
        # Apply reflection if enabled
        should_reflect = enable_reflection if enable_reflection is not None else self.enable_reflection
        
        if should_reflect and entries:
            entries = self._apply_reflection(query, entries, query_analysis)
        
        # Calculate metrics
        retrieval_time = time.time() - start_time
        total_tokens = sum(len(e.lossless_restatement.split()) for e in entries)
        
        # Estimate coverage (simplified)
        coverage = min(100, len(entries) * 20) if entries else 0
        
        result = RetrievalResult(
            entries=entries,
            total_tokens=total_tokens,
            retrieval_time=retrieval_time,
            coverage_percentage=coverage
        )
        
        print(f"[Retriever] Retrieved {len(entries)} entries in {retrieval_time:.2f}s ({total_tokens} tokens)")
        
        return result
    
    def _apply_reflection(
        self,
        query: str,
        initial_entries: List[MemoryEntry],
        query_analysis: Dict[str, Any]
    ) -> List[MemoryEntry]:
        """
        Apply reflection-based additional retrieval
        
        Args:
            query: Original query
            initial_entries: Initially retrieved entries
            query_analysis: Query analysis results
            
        Returns:
            Enhanced list of entries after reflection
        """
        current_entries = initial_entries
        
        for round_num in range(self.max_reflection_rounds):
            print(f"\n[Retriever] Reflection Round {round_num + 1}")
            
            # Format current contexts
            contexts = [e.lossless_restatement for e in current_entries]
            
            # Check information completeness
            assessment = self.llm_client.assess_information_completeness(query, contexts)
            
            coverage = assessment.get("coverage_percentage", 0)
            print(f"[Retriever] Coverage: {coverage}% - {assessment.get('reasoning', '')}")
            
            if coverage >= 80:
                print(f"[Retriever] Information sufficient, stopping reflection")
                break
            
            # Generate additional queries
            additional_queries = self.llm_client.generate_additional_queries(query, contexts)
            
            if not additional_queries:
                print(f"[Retriever] No additional queries generated")
                break
            
            print(f"[Retriever] Generated {len(additional_queries)} additional queries")
            
            # Execute additional searches
            additional_entries = []
            for add_query in additional_queries:
                results = self.vector_store.semantic_search(add_query, top_k=3)
                additional_entries.extend(results)
            
            # Merge and deduplicate
            if additional_entries:
                all_entries = current_entries + additional_entries
                seen_ids = set()
                merged = []
                
                for entry in all_entries:
                    if entry.entry_id not in seen_ids:
                        seen_ids.add(entry.entry_id)
                        merged.append(entry)
                
                current_entries = merged
                print(f"[Retriever] After merge: {len(current_entries)} entries")
        
        return current_entries
    
    def retrieve_simple(
        self,
        query: str,
        top_k: int = 5
    ) -> List[MemoryEntry]:
        """
        Simple semantic retrieval (fallback)
        
        Args:
            query: Search query
            top_k: Number of results
            
        Returns:
            List of relevant MemoryEntry
        """
        return self.vector_store.semantic_search(query, top_k=top_k)
