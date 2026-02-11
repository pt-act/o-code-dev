"""
Memory Configuration - Settings for SimpleMem integration

Default configuration values for memory system components.
"""

# Vector Store Settings
MEMORY_DB_PATH = ".voyager/memory"
MEMORY_TABLE_NAME = "memory_entries"

# Embedding Settings
EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMENSION = 1024

# Memory Builder Settings
DEFAULT_WINDOW_SIZE = 5

# Retrieval Settings
DEFAULT_BASE_TOP_K = 5
COMPLEXITY_FACTOR = 2.0  # Multiplier for high-complexity queries

# Reflection Settings
DEFAULT_ENABLE_PLANNING = True
DEFAULT_ENABLE_REFLECTION = True
DEFAULT_MAX_REFLECTION_ROUNDS = 2

# Retrieval layer weights (for hybrid scoring)
SEMANTIC_WEIGHT = 1.0
KEYWORD_WEIGHT = 0.5
STRUCTURED_WEIGHT = 0.3


def get_memory_config() -> dict:
    """
    Get complete memory configuration
    
    Returns:
        Dictionary with all memory settings
    """
    return {
        "db_path": MEMORY_DB_PATH,
        "table_name": MEMORY_TABLE_NAME,
        "embedding": {
            "model": EMBEDDING_MODEL,
            "dimension": EMBEDDING_DIMENSION
        },
        "builder": {
            "window_size": DEFAULT_WINDOW_SIZE
        },
        "retriever": {
            "base_top_k": DEFAULT_BASE_TOP_K,
            "complexity_factor": COMPLEXITY_FACTOR
        },
        "reflection": {
            "enable_planning": DEFAULT_ENABLE_PLANNING,
            "enable_reflection": DEFAULT_ENABLE_REFLECTION,
            "max_rounds": DEFAULT_MAX_REFLECTION_ROUNDS
        },
        "weights": {
            "semantic": SEMANTIC_WEIGHT,
            "keyword": KEYWORD_WEIGHT,
            "structured": STRUCTURED_WEIGHT
        }
    }
