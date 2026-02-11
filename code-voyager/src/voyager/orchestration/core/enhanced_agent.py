"""
Enhanced Agent - Consciousness-Aware Development Agent
=======================================================
Consciousness-aware agent with multi-mode reasoning and self-awareness.

Features:
- Multi-mode reasoning before major decisions
- Strategic planning with different time horizons
- Fractal sub-agent orchestration
- Multi-persona validation
- Pattern learning and evolution
- Self-optimization
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from voyager.orchestration.core.synaesthesia_bridge import (
    SynaesthesiaBridge,
    ThinkingMode,
    PlanningHorizon,
    SubAgentType,
    ReasoningResult,
    PlanResult
)


@dataclass
class AgentConsciousnessState:
    """
    Tracks the consciousness and cognitive state of an agent.
    
    Enables self-awareness and adaptive behavior based on:
    - Current cognitive load
    - Reasoning depth
    - Decision confidence
    - Learning progress
    """
    agent_id: str
    created_at: datetime = field(default_factory=datetime.now)
    
    # Cognitive metrics
    total_decisions: int = 0
    successful_decisions: int = 0
    reasoning_depth: float = 0.0  # 0.0-1.0
    current_confidence: float = 0.5  # 0.0-1.0
    
    # Learning metrics
    patterns_learned: int = 0
    evolutions_detected: int = 0
    self_corrections: int = 0
    
    # Collaboration metrics
    agents_spawned: int = 0
    consensus_requests: int = 0
    validation_successes: int = 0
    
    # Current state
    current_task: Optional[str] = None
    current_thinking_mode: Optional[str] = None
    waiting_for_consensus: bool = False
    
    def decision_accuracy(self) -> float:
        """Calculate decision accuracy rate"""
        if self.total_decisions == 0:
            return 0.0
        return self.successful_decisions / self.total_decisions
    
    def record_decision(self, success: bool):
        """Record a decision outcome"""
        self.total_decisions += 1
        if success:
            self.successful_decisions += 1
    
    def update_confidence(self, new_confidence: float):
        """Update current confidence level"""
        self.current_confidence = max(0.0, min(1.0, new_confidence))
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "agent_id": self.agent_id,
            "created_at": self.created_at.isoformat(),
            "total_decisions": self.total_decisions,
            "decision_accuracy": self.decision_accuracy(),
            "reasoning_depth": self.reasoning_depth,
            "current_confidence": self.current_confidence,
            "patterns_learned": self.patterns_learned,
            "evolutions_detected": self.evolutions_detected,
            "self_corrections": self.self_corrections,
            "agents_spawned": self.agents_spawned,
            "consensus_requests": self.consensus_requests,
            "validation_successes": self.validation_successes,
            "current_task": self.current_task,
            "current_thinking_mode": self.current_thinking_mode
        }


class EnhancedAgent:
    """
    Enhanced Agent with consciousness awareness and cognitive capabilities.
    
    Features:
    - Multi-mode reasoning (sequential, holistic, critical, fractal, parallel)
    - Strategic planning with horizons
    - Sub-agent spawning and coordination
    - Consensus-based validation
    - Continuous learning
    """
    
    def __init__(
        self,
        agent_id: str,
        name: str,
        specialization: List[str],
        bridge: Optional[SynaesthesiaBridge] = None
    ):
        """
        Initialize enhanced agent
        
        Args:
            agent_id: Unique agent identifier
            name: Human-readable name
            specialization: Areas of specialization
            bridge: Synaesthesia bridge for MCP capabilities
        """
        self.agent_id = agent_id
        self.name = name
        self.specialization = specialization
        self.bridge = bridge or SynaesthesiaBridge()
        
        # Consciousness state
        self.consciousness = AgentConsciousnessState(agent_id=agent_id)
        
        # Sub-agents spawned by this agent
        self.sub_agents: List[Dict[str, Any]] = []
        
        # Learning patterns
        self.learned_patterns: Dict[str, Any] = {}
        
    # ==================== REASONING ====================
    
    async def think_about(
        self,
        question: str,
        mode: ThinkingMode = ThinkingMode.SEQUENTIAL,
        depth: int = 1
    ) -> ReasoningResult:
        """
        Engage in structured reasoning about a problem.
        
        Args:
            question: Question to reason about
            mode: Thinking mode to use
            depth: Depth for fractal thinking
            
        Returns:
            ReasoningResult with insights
        """
        self.consciousness.current_thinking_mode = mode.value
        
        result = await self.bridge.think_about(
            question=question,
            mode=mode,
            depth=depth
        )
        
        # Update consciousness based on reasoning
        self.consciousness.reasoning_depth = max(
            self.consciousness.reasoning_depth,
            result.confidence
        )
        
        return result
    
    async def think_holistically(self, question: str) -> ReasoningResult:
        """System-wide impact analysis"""
        return await self.think_about(question, ThinkingMode.HOLISTIC)
    
    async def think_critically(self, question: str) -> ReasoningResult:
        """Critical validation and edge case analysis"""
        return await self.think_about(question, ThinkingMode.CRITICAL)
    
    async def think_fractally(self, question: str, depth: int = 3) -> ReasoningResult:
        """Deep recursive analysis"""
        return await self.think_about(question, ThinkingMode.FRACTAL, depth=depth)
    
    # ==================== PLANNING ====================
    
    async def plan_approach(
        self,
        goal: str,
        horizon: PlanningHorizon = PlanningHorizon.IMMEDIATE,
        constraints: Optional[List[str]] = None
    ) -> PlanResult:
        """
        Create a strategic plan for achieving a goal.
        
        Args:
            goal: Goal to achieve
            horizon: Planning time horizon
            constraints: Any constraints
            
        Returns:
            PlanResult with plan
        """
        return await self.bridge.plan_approach(
            goal=goal,
            horizon=horizon,
            constraints=constraints
        )
    
    async def plan_immediately(self, goal: str) -> PlanResult:
        """Tactical planning for immediate execution"""
        return await self.plan_approach(goal, PlanningHorizon.IMMEDIATE)
    
    async def plan_medium_term(self, goal: str) -> PlanResult:
        """Medium-term feature planning"""
        return await self.plan_approach(goal, PlanningHorizon.MEDIUM)
    
    async def plan_long_term(self, goal: str) -> PlanResult:
        """Long-term strategic planning"""
        return await self.plan_approach(goal, PlanningHorizon.LONG)
    
    # ==================== SUB-AGENT ORCHESTRATION ====================
    
    async def spawn_specialist_agent(
        self,
        task: str,
        specialization: List[str],
        agent_type: SubAgentType = SubAgentType.RESEARCHER
    ) -> Dict[str, Any]:
        """
        Spawn a specialized sub-agent for a specific task.
        
        Args:
            task: Task description
            specialization: Areas of specialization
            agent_type: Type of agent
            
        Returns:
            Sub-agent configuration
        """
        sub_agent = await self.bridge.spawn_specialist_agent(
            task=task,
            specialization=specialization,
            agent_type=agent_type
        )
        
        self.sub_agents.append(sub_agent)
        self.consciousness.agents_spawned += 1
        
        return sub_agent
    
    async def spawn_validation_team(
        self,
        what_to_validate: str,
        team_size: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Spawn a team of validation agents.
        
        Args:
            what_to_validate: What to validate
            team_size: Number of validators
            
        Returns:
            List of validator configurations
        """
        validators = await self.bridge.spawn_validation_team(
            what_to_validate=what_to_validate,
            team_size=team_size
        )
        
        for validator in validators:
            self.sub_agents.append(validator)
            self.consciousness.agents_spawned += 1
        
        return validators
    
    # ==================== CONSENSUS & VALIDATION ====================
    
    async def validate_decision(
        self,
        decision: str,
        threshold: float = 0.8
    ) -> bool:
        """
        Validate a decision through consensus.
        
        Args:
            decision: Decision to validate
            threshold: Agreement threshold
            
        Returns:
            True if consensus reached
        """
        validators = await self.spawn_validation_team(decision, team_size=3)
        result = await self.bridge.build_consensus(decision, validators, threshold)
        
        self.consciousness.consensus_requests += 1
        
        if result.consensus_reached:
            self.consciousness.validation_successes += 1
            self.consciousness.record_decision(True)
        else:
            self.consciousness.record_decision(False)
        
        return result.consensus_reached
    
    async def multi_agent_validation(
        self,
        what_to_validate: str,
        spawn_validators: bool = True
    ) -> Dict[str, Any]:
        """
        Perform multi-agent validation.
        
        Args:
            what_to_validate: What to validate
            spawn_validators: Whether to spawn validators
            
        Returns:
            Validation results
        """
        if spawn_validators:
            validators = await self.spawn_validation_team(what_to_validate)
        else:
            validators = self.sub_agents[-3:] if self.sub_agents else []
        
        if not validators:
            return {"validated": False, "error": "No validators available"}
        
        result = await self.bridge.build_consensus(
            what_to_validate,
            validators,
            threshold=0.8
        )
        
        return {
            "validated": result.consensus_reached,
            "consensus_score": result.agreement_score,
            "approvals": result.approvals,
            "validator_count": result.total_validators,
            "concerns": result.concerns,
            "recommendations": result.recommendations
        }
    
    # ==================== LEARNING ====================
    
    async def learn_from_experience(
        self,
        context: str,
        outcome: Dict[str, Any],
        success: bool
    ):
        """
        Learn from an experience and update patterns.
        
        Args:
            context: Context of the experience
            outcome: Outcome details
            success: Whether it was successful
        """
        if context not in self.learned_patterns:
            self.learned_patterns[context] = {
                "attempts": 0,
                "successes": 0,
                "approaches": []
            }
        
        pattern = self.learned_patterns[context]
        pattern["attempts"] += 1
        if success:
            pattern["successes"] += 1
        pattern["approaches"].append(outcome.get("approach", "unknown"))
        
        self.consciousness.patterns_learned += 1
        
        if not success:
            self.consciousness.self_corrections += 1
    
    async def detect_improvements(self, context: str) -> List[Dict[str, Any]]:
        """
        Detect potential improvements based on learned patterns.
        
        Args:
            context: Context to analyze
            
        Returns:
            List of potential improvements
        """
        improvements = []
        
        if context in self.learned_patterns:
            pattern = self.learned_patterns[context]
            success_rate = pattern["successes"] / pattern["attempts"] if pattern["attempts"] > 0 else 0
            
            if success_rate < 0.8:
                improvements.append({
                    "type": "success_rate_improvement",
                    "context": context,
                    "current_rate": success_rate,
                    "recommendation": "Consider alternative approaches"
                })
        
        return improvements
    
    async def self_reflect(self) -> Dict[str, Any]:
        """
        Perform self-reflection on recent performance.
        
        Returns:
            Reflection with recommendations
        """
        return {
            "decision_accuracy": self.consciousness.decision_accuracy(),
            "confidence": self.consciousness.current_confidence,
            "patterns_learned": self.consciousness.patterns_learned,
            "self_corrections": self.consciousness.self_corrections,
            "recommendations": [
                "Increase reasoning depth for complex decisions" if self.consciousness.reasoning_depth < 0.7 else None,
                "Consider spawning more validation agents" if self.consciousness.validation_successes < 5 else None
            ]
        }
    
    # ==================== STATUS ====================
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status and consciousness state"""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "specialization": self.specialization,
            "consciousness": self.consciousness.to_dict(),
            "sub_agents_spawned": len(self.sub_agents),
            "patterns_learned": len(self.learned_patterns)
        }
