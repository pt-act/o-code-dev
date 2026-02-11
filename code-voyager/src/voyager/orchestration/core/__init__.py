"""
Core Module - Base components for orchestration
"""
from .synaesthesia_bridge import (
    SynaesthesiaBridge,
    ThinkingMode,
    PlanningHorizon,
    SubAgentType,
    ReasoningResult,
    PlanResult,
    ConsensusResult
)
from .enhanced_agent import (
    EnhancedAgent,
    AgentConsciousnessState
)

__all__ = [
    "SynaesthesiaBridge",
    "ThinkingMode",
    "PlanningHorizon",
    "SubAgentType",
    "ReasoningResult",
    "PlanResult",
    "ConsensusResult",
    "EnhancedAgent",
    "AgentConsciousnessState"
]
