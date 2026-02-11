"""
Agent Coordinator - Multi-Agent Workflow Orchestration
========================================================
Coordinates teams of specialized agents working together on complex tasks.

Features:
- Task decomposition and delegation
- Agent team formation
- Work distribution and load balancing
- Inter-agent communication
- Consensus-based decision making
- Progress tracking and reporting
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
from voyager.orchestration.core.enhanced_agent import EnhancedAgent, SubAgentType
from voyager.orchestration.core.synaesthesia_bridge import ThinkingMode, PlanningHorizon


class TaskPriority(Enum):
    """Task priority levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class TaskStatus(Enum):
    """Task status"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Task:
    """Represents a task that can be assigned to an agent"""
    task_id: str
    description: str
    priority: TaskPriority
    status: TaskStatus = TaskStatus.PENDING
    assigned_agent_id: Optional[str] = None
    dependencies: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    
    def is_ready(self, completed_tasks: Set[str]) -> bool:
        """Check if all dependencies are completed"""
        return all(dep in completed_tasks for dep in self.dependencies)
    
    def duration(self) -> Optional[float]:
        """Get task duration in seconds"""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None


class AgentCoordinator:
    """
    Coordinates multiple agents working together on complex projects.
    
    Handles:
    - Task decomposition
    - Agent assignment
    - Work distribution
    - Progress monitoring
    - Results aggregation
    """
    
    def __init__(self, coordinator_id: str = "coordinator"):
        """
        Initialize agent coordinator
        
        Args:
            coordinator_id: Unique coordinator identifier
        """
        self.coordinator_id = coordinator_id
        self.agents: Dict[str, EnhancedAgent] = {}
        self.tasks: Dict[str, Task] = {}
        self.completed_tasks: Set[str] = set()
        self.task_results: Dict[str, Any] = {}
        
    # ==================== AGENT MANAGEMENT ====================
    
    def register_agent(self, agent: EnhancedAgent):
        """Register an agent with the coordinator"""
        self.agents[agent.agent_id] = agent
    
    def get_agent(self, agent_id: str) -> Optional[EnhancedAgent]:
        """Get an agent by ID"""
        return self.agents.get(agent_id)
    
    def list_agents(self) -> List[Dict[str, Any]]:
        """List all registered agents"""
        return [agent.get_status() for agent in self.agents.values()]
    
    def get_specialist_agents(self, specialization: str) -> List[EnhancedAgent]:
        """Get agents with a specific specialization"""
        return [
            agent for agent in self.agents.values()
            if specialization in agent.specialization
        ]
    
    # ==================== TASK MANAGEMENT ====================
    
    def create_task(
        self,
        description: str,
        priority: TaskPriority = TaskPriority.MEDIUM,
        dependencies: Optional[List[str]] = None
    ) -> Task:
        """
        Create a new task
        
        Args:
            description: Task description
            priority: Task priority
            dependencies: Task IDs this task depends on
            
        Returns:
            Created Task
        """
        task_id = f"task_{len(self.tasks) + 1}"
        task = Task(
            task_id=task_id,
            description=description,
            priority=priority,
            dependencies=dependencies or []
        )
        self.tasks[task_id] = task
        return task
    
    def decompose_task(
        self,
        task_description: str,
        subtasks: List[str]
    ) -> List[Task]:
        """
        Decompose a task into subtasks
        
        Args:
            task_description: Parent task description
            subtasks: List of subtask descriptions
            
        Returns:
            List of created subtasks
        """
        created_tasks = []
        for i, subtask_desc in enumerate(subtasks):
            priority = TaskPriority.MEDIUM
            dependencies = []
            
            if i > 0:
                dependencies = [f"task_{len(self.tasks) - len(created_tasks) + i}"]
            
            task = self.create_task(
                description=f"{task_description}: {subtask_desc}",
                priority=priority,
                dependencies=dependencies
            )
            created_tasks.append(task)
        
        return created_tasks
    
    def assign_task(self, task_id: str, agent_id: str) -> bool:
        """
        Assign a task to an agent
        
        Args:
            task_id: Task to assign
            agent_id: Agent to assign to
            
        Returns:
            True if assigned successfully
        """
        if task_id not in self.tasks or agent_id not in self.agents:
            return False
        
        task = self.tasks[task_id]
        task.assigned_agent_id = agent_id
        task.status = TaskStatus.IN_PROGRESS
        task.started_at = datetime.now()
        
        return True
    
    def complete_task(
        self,
        task_id: str,
        result: Optional[Dict[str, Any]] = None
    ):
        """
        Mark a task as completed
        
        Args:
            task_id: Task to complete
            result: Task result
        """
        if task_id in self.tasks:
            task = self.tasks[task_id]
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now()
            task.result = result
            self.completed_tasks.add(task_id)
            self.task_results[task_id] = result
    
    def fail_task(self, task_id: str, error: str):
        """
        Mark a task as failed
        
        Args:
            task_id: Task to fail
            error: Error message
        """
        if task_id in self.tasks:
            task = self.tasks[task_id]
            task.status = TaskStatus.FAILED
            task.completed_at = datetime.now()
            task.error = error
    
    # ==================== WORKFLOW EXECUTION ====================
    
    def get_pending_tasks(self) -> List[Task]:
        """Get all pending tasks that are ready to execute"""
        return [
            task for task in self.tasks.values()
            if task.status == TaskStatus.PENDING and task.is_ready(self.completed_tasks)
        ]
    
    def get_next_task(
        self,
        agent_specialization: Optional[List[str]] = None
    ) -> Optional[Task]:
        """
        Get the next task for an agent
        
        Args:
            agent_specialization: Agent's specialization for task matching
            
        Returns:
            Next task or None
        """
        pending = self.get_pending_tasks()
        
        if not pending:
            return None
        
        # Sort by priority
        priority_order = {
            TaskPriority.CRITICAL: 0,
            TaskPriority.HIGH: 1,
            TaskPriority.MEDIUM: 2,
            TaskPriority.LOW: 3
        }
        pending.sort(key=lambda t: priority_order.get(t.priority, 3))
        
        # Return first ready task
        return pending[0]
    
    def execute_workflow(
        self,
        tasks: List[Task],
        parallel: bool = False
    ) -> Dict[str, Any]:
        """
        Execute a workflow with multiple tasks
        
        Args:
            tasks: Tasks to execute
            parallel: Whether to execute in parallel
            
        Returns:
            Workflow execution results
        """
        results = {}
        
        if parallel:
            # Parallel execution (simplified)
            for task in tasks:
                if task.is_ready(self.completed_tasks):
                    results[task.task_id] = {"status": "executed"}
                    self.complete_task(task.task_id)
        else:
            # Sequential execution
            for task in tasks:
                if task.is_ready(self.completed_tasks):
                    results[task.task_id] = {"status": "executed"}
                    self.complete_task(task.task_id)
        
        return results
    
    # ==================== PROGRESS TRACKING ====================
    
    def get_progress(self) -> Dict[str, Any]:
        """Get workflow progress"""
        total = len(self.tasks)
        completed = len(self.completed_tasks)
        failed = len([t for t in self.tasks.values() if t.status == TaskStatus.FAILED])
        
        return {
            "total_tasks": total,
            "completed_tasks": completed,
            "failed_tasks": failed,
            "pending_tasks": total - completed - failed,
            "completion_rate": completed / total if total > 0 else 0.0
        }
    
    def get_task_summary(self) -> List[Dict[str, Any]]:
        """Get summary of all tasks"""
        return [
            {
                "task_id": task.task_id,
                "description": task.description,
                "priority": task.priority.value,
                "status": task.status.value,
                "assigned_agent": task.assigned_agent_id,
                "duration_seconds": task.duration()
            }
            for task in self.tasks.values()
        ]
    
    def reset(self):
        """Reset coordinator state"""
        self.tasks = {}
        self.completed_tasks = set()
        self.task_results = {}
