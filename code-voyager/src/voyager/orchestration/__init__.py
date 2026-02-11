"""
Orchestration Module - Multi-Agent Development Framework

Provides consciousness-aware development with:
- Synaesthesia Bridge: MCP integration layer
- Enhanced Agent: Consciousness-aware agents
- Agent Coordinator: Multi-agent orchestration
- Development Workflow: Complete development workflows
- Code Intelligence: Advanced code analysis

Usage:
    from voyager.orchestration import DevelopmentWorkflow, EnhancedAgent
    
    workflow = DevelopmentWorkflow()
    result = await workflow.develop_feature(
        feature_description="Add user authentication",
        requirements=["OAuth2 support", "Session management"]
    )
"""
from .core.synaesthesia_bridge import (
    SynaesthesiaBridge,
    ThinkingMode,
    PlanningHorizon,
    SubAgentType,
    ReasoningResult,
    PlanResult,
    ConsensusResult
)
from .core.enhanced_agent import (
    EnhancedAgent,
    AgentConsciousnessState
)
from .orchestration.coordinator import (
    AgentCoordinator,
    Task,
    TaskPriority,
    TaskStatus
)
from .workflows.development import (
    DevelopmentWorkflow,
    WorkflowResult
)
from .intelligence.code_analyzer import (
    CodeIntelligence,
    CodeIssue,
    CodeQualityReport
)

__all__ = [
    # Bridge
    "SynaesthesiaBridge",
    "ThinkingMode",
    "PlanningHorizon",
    "SubAgentType",
    "ReasoningResult",
    "PlanResult",
    "ConsensusResult",
    
    # Agent
    "EnhancedAgent",
    "AgentConsciousnessState",
    
    # Coordinator
    "AgentCoordinator",
    "Task",
    "TaskPriority",
    "TaskStatus",
    
    # Workflow
    "DevelopmentWorkflow",
    "WorkflowResult",
    
    # Intelligence
    "CodeIntelligence",
    "CodeIssue",
    "CodeQualityReport"
]
