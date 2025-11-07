"""Data models for tasks and projects in the NeuroExecutive system."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
import uuid


class TaskStatus(str, Enum):
    """Task status enum."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    PAUSED = "paused"


class EnergyCost(str, Enum):
    """Energy cost levels for tasks."""

    LOW = "low"  # Minimal cognitive load
    MEDIUM = "medium"  # Moderate focus required
    HIGH = "high"  # Deep focus and sustained attention needed


class BurnoutLevel(str, Enum):
    """Burnout level indicators."""

    LOW = "low"  # Well-rested, high capacity
    MEDIUM = "medium"  # Some fatigue, reduced capacity
    HIGH = "high"  # Significant exhaustion, minimal capacity
    CRITICAL = "critical"  # Severe burnout, rest needed


@dataclass
class Task:
    """Represents a micro-task (5-10 minutes) with executive function support."""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    title: str = ""
    description: str = ""
    start_point: str = ""  # Clear instruction on where to begin
    success_criteria: str = ""  # What "done" looks like
    estimated_minutes: int = 5  # Target: 5-10 minutes
    energy_cost: EnergyCost = EnergyCost.MEDIUM
    priority_score: float = 0.0
    deadline: Optional[datetime] = None
    dependencies: list[str] = field(default_factory=list)  # List of task IDs
    status: TaskStatus = TaskStatus.PENDING
    context: str = ""  # Additional context or notes
    parent_project_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    actual_minutes: Optional[int] = None
    notes_source: Optional[str] = None  # Apple Note reference

    def to_dict(self) -> dict:
        """Convert task to dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "start_point": self.start_point,
            "success_criteria": self.success_criteria,
            "estimated_minutes": self.estimated_minutes,
            "energy_cost": self.energy_cost.value,
            "priority_score": self.priority_score,
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "dependencies": self.dependencies,
            "status": self.status.value,
            "context": self.context,
            "parent_project_id": self.parent_project_id,
            "created_at": self.created_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "actual_minutes": self.actual_minutes,
            "notes_source": self.notes_source,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Create task from dictionary."""
        task = cls(
            id=data.get("id", str(uuid.uuid4())),
            title=data.get("title", ""),
            description=data.get("description", ""),
            start_point=data.get("start_point", ""),
            success_criteria=data.get("success_criteria", ""),
            estimated_minutes=data.get("estimated_minutes", 5),
            energy_cost=EnergyCost(data.get("energy_cost", "medium")),
            priority_score=data.get("priority_score", 0.0),
            deadline=datetime.fromisoformat(data["deadline"])
            if data.get("deadline")
            else None,
            dependencies=data.get("dependencies", []),
            status=TaskStatus(data.get("status", "pending")),
            context=data.get("context", ""),
            parent_project_id=data.get("parent_project_id"),
            created_at=datetime.fromisoformat(data["created_at"])
            if data.get("created_at")
            else datetime.now(),
            completed_at=datetime.fromisoformat(data["completed_at"])
            if data.get("completed_at")
            else None,
            actual_minutes=data.get("actual_minutes"),
            notes_source=data.get("notes_source"),
        )
        return task

    def is_ready(self, completed_task_ids: set[str]) -> bool:
        """Check if task is ready to be worked on (dependencies met)."""
        if self.status != TaskStatus.PENDING:
            return False
        return all(dep_id in completed_task_ids for dep_id in self.dependencies)


@dataclass
class Project:
    """Represents a larger project broken down into micro-tasks."""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    title: str = ""
    description: str = ""
    goal: str = ""  # Clear goal statement
    status: TaskStatus = TaskStatus.PENDING
    deadline: Optional[datetime] = None
    task_ids: list[str] = field(default_factory=list)  # References to Task IDs
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    notes_source: Optional[str] = None  # Apple Note reference
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert project to dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "goal": self.goal,
            "status": self.status.value,
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "task_ids": self.task_ids,
            "created_at": self.created_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "notes_source": self.notes_source,
            "tags": self.tags,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        """Create project from dictionary."""
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            title=data.get("title", ""),
            description=data.get("description", ""),
            goal=data.get("goal", ""),
            status=TaskStatus(data.get("status", "pending")),
            deadline=datetime.fromisoformat(data["deadline"])
            if data.get("deadline")
            else None,
            task_ids=data.get("task_ids", []),
            created_at=datetime.fromisoformat(data["created_at"])
            if data.get("created_at")
            else datetime.now(),
            completed_at=datetime.fromisoformat(data["completed_at"])
            if data.get("completed_at")
            else None,
            notes_source=data.get("notes_source"),
            tags=data.get("tags", []),
        )

    def get_completion_percentage(self, tasks: list[Task]) -> float:
        """Calculate project completion percentage."""
        if not self.task_ids:
            return 0.0
        project_tasks = [t for t in tasks if t.id in self.task_ids]
        if not project_tasks:
            return 0.0
        completed = sum(1 for t in project_tasks if t.status == TaskStatus.COMPLETED)
        return (completed / len(project_tasks)) * 100
