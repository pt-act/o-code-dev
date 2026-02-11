"""
LLM Client - Wrapper for LLM operations in memory system

Provides chat completion and JSON extraction for memory building and retrieval.
"""
from typing import List, Optional, Dict, Any
import json


# Type aliases for messages
Message = Dict[str, str]


class MemoryLLMClient:
    """
    LLM Client wrapper for memory system operations
    
    Handles:
    - Chat completion for memory building and retrieval
    - JSON response parsing
    - Response formatting for structured outputs
    """
    
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        """
        Initialize LLM client
        
        Args:
            api_key: Optional API key
            base_url: Optional custom base URL
        """
        self.api_key = api_key
        self.base_url = base_url
    
    def chat_completion(
        self,
        messages: List[Message],
        temperature: float = 0.1,
        max_tokens: Optional[int] = None,
        response_format: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Execute chat completion
        
        Args:
            messages: List of messages in conversation format
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens in response
            response_format: Optional response format (e.g., {"type": "json_object"})
            
        Returns:
            Raw response text from LLM
        """
        # TODO: Implement actual LLM API call
        # For now, return placeholder
        return "Placeholder response"
    
    def extract_json(self, response: str) -> Any:
        """
        Extract JSON from LLM response
        
        Handles various response formats:
        - Pure JSON
        - JSON wrapped in markdown code blocks
        - JSON embedded in text
        
        Args:
            response: Raw LLM response text
            
        Returns:
            Parsed JSON data
            
        Raises:
            ValueError: If JSON cannot be extracted
        """
        # Try direct parsing first
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass
        
        # Try extracting from markdown code blocks
        import re
        code_block_pattern = r'```(?:json)?\s*\n?(.*?)\n?```'
        matches = re.findall(code_block_pattern, response, re.DOTALL)
        
        if matches:
            for match in matches:
                try:
                    return json.loads(match.strip())
                except json.JSONDecodeError:
                    continue
        
        # Try finding JSON-like patterns
        json_pattern = r'\{[^{}]*\}'
        for match in re.finditer(json_pattern, response):
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                continue
        
        raise ValueError(f"Could not extract JSON from response: {response[:200]}...")
    
    def analyze_query(self, query: str) -> Dict[str, Any]:
        """
        Analyze query to extract structured information
        
        Args:
            query: Natural language query
            
        Returns:
            Dictionary with extracted keywords, entities, time, location
        """
        prompt = f"""Analyze this query and extract key information:

Query: {query}

Extract:
1. keywords: List of important keywords
2. persons: Person names mentioned
3. time_expression: Time expression if any
4. location: Location if any
5. entities: Companies, products, or organizations

Return as JSON."""
        
        messages = [
            {"role": "system", "content": "You are a query analysis assistant. Output valid JSON."},
            {"role": "user", "content": prompt}
        ]
        
        response = self.chat_completion(messages, temperature=0.1)
        return self.extract_json(response)
    
    def generate_memory_entries(
        self,
        dialogues: List[Dict[str, str]],
        previous_context: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate atomic memory entries from dialogues
        
        Args:
            dialogues: List of dialogue dicts with speaker, content, timestamp
            previous_context: Optional context from previous window
            
        Returns:
            List of memory entry dicts
        """
        dialogue_text = "\n".join([
            f"[{d.get('timestamp', 'N/A')}] {d['speaker']}: {d['content']}"
            for d in dialogues
        ])
        
        prompt = f"""Extract all valuable information from these dialogues and convert to atomic, unambiguous memory entries.

{dialogue_text}

Requirements:
1. Generate enough entries to capture ALL information
2. NO pronouns (he, she, it, they) - use actual names
3. NO relative time (yesterday, tomorrow) - use absolute ISO timestamps
4. Each entry must be a complete, independent sentence
5. Include: keywords, timestamp, location, persons, entities, topic

Return as JSON array."""
        
        if previous_context:
            prompt = f"Previous entries for reference:\n{previous_context}\n\n" + prompt
        
        messages = [
            {"role": "system", "content": "You are an information extraction assistant. Output valid JSON."},
            {"role": "user", "content": prompt}
        ]
        
        response = self.chat_completion(messages, temperature=0.1)
        result = self.extract_json(response)
        
        if isinstance(result, list):
            return result
        elif isinstance(result, dict) and "entries" in result:
            return result["entries"]
        else:
            return []
    
    def assess_information_completeness(
        self,
        query: str,
        contexts: List[str]
    ) -> Dict[str, Any]:
        """
        Assess if retrieved contexts are sufficient to answer query
        
        Args:
            query: Original user query
            contexts: Retrieved context texts
            
        Returns:
            Assessment result with coverage percentage and missing info
        """
        context_str = "\n".join([f"[Info {i+1}] {c}" for i, c in enumerate(contexts)])
        
        prompt = f"""Assess if this information is sufficient to answer the query:

Query: {query}

Available Information:
{context_str}

Return JSON with:
- assessment: "complete" or "incomplete"
- reasoning: Brief explanation
- missing_info: List of missing information types
- coverage_percentage: 0-100 estimate"""

        messages = [
            {"role": "system", "content": "You are an information adequacy evaluator. Output valid JSON."},
            {"role": "user", "content": prompt}
        ]
        
        response = self.chat_completion(messages, temperature=0.1)
        return self.extract_json(response)
    
    def generate_additional_queries(
        self,
        query: str,
        current_contexts: List[str]
    ) -> List[str]:
        """
        Generate additional search queries for missing information
        
        Args:
            query: Original query
            current_contexts: Currently available context
            
        Returns:
            List of additional search queries
        """
        context_str = "\n".join(current_contexts)
        
        prompt = f"""What specific information is still needed to answer this query?

Query: {query}

Current Information:
{context_str}

Generate 2-4 targeted queries to find missing information. Return as JSON with 'queries' array."""

        messages = [
            {"role": "system", "content": "You are a search strategy assistant. Output valid JSON."},
            {"role": "user", "content": prompt}
        ]
        
        response = self.chat_completion(messages, temperature=0.3)
        result = self.extract_json(response)
        return result.get("queries", [])
    
    def estimate_query_complexity(self, query: str) -> float:
        """
        Estimate query complexity for adaptive retrieval depth
        
        Args:
            query: User query
            
        Returns:
            Complexity score 0-1 (1 = most complex)
        """
        # Simple heuristic: complexity based on query characteristics
        complexity_indicators = [
            len(query.split()) > 10,  # Long queries
            "when" in query.lower() or "where" in query.lower() or "how" in query.lower(),  # Question words
            "and" in query.lower() or "or" in query.lower(),  # Compound queries
            "why" in query.lower(),  # Explanatory queries
        ]
        
        base_complexity = 0.3  # Base complexity
        indicator_weight = 0.15  # Weight per indicator
        
        complexity = base_complexity + sum(
            indicator_weight for indicator in complexity_indicators if indicator
        )
        
        return min(1.0, complexity)
