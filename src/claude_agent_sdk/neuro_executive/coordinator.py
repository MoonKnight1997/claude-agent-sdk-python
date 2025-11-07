"""Main NeuroExecutive Coordinator agent."""

import json
from pathlib import Path
from typing import Optional
from datetime import datetime

from claude_agent_sdk import ClaudeAgentOptions

from .cognitive_state import CognitiveState, CognitiveStateManager
from .task_models import Task, Project, TaskStatus
from .task_decomposer import TaskDecomposer
from .priority_manager import PriorityManager
from .apple_notes import AppleNotesConnector


class NeuroExecutiveCoordinator:
    """
    Main coordinator for executive function support.

    This agent acts as an external executive function system, managing:
    - Daily cognitive capacity assessment
    - Project decomposition into micro-tasks
    - Dynamic task prioritization
    - Integration with existing note systems
    """

    def __init__(
        self,
        storage_path: Optional[Path] = None,
        claude_options: Optional[ClaudeAgentOptions] = None,
    ):
        """
        Initialize the NeuroExecutive Coordinator.

        Args:
            storage_path: Path to store coordinator data
                         (defaults to ~/.neuro_executive/)
            claude_options: Options for Claude API configuration
        """
        # Set up storage
        if storage_path is None:
            storage_path = Path.home() / ".neuro_executive"
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)

        # Initialize components
        self.cognitive_manager = CognitiveStateManager(
            storage_path / "cognitive_state.json"
        )
        self.task_decomposer = TaskDecomposer(options=claude_options)
        self.priority_manager = PriorityManager()
        self.apple_notes = AppleNotesConnector(task_decomposer=self.task_decomposer)

        # Load or initialize task/project storage
        self.projects: list[Project] = []
        self.tasks: list[Task] = []
        self._load_data()

        # Session tracking
        self.current_session_start: Optional[datetime] = None
        self.current_session_tasks_completed: int = 0
        self.current_session_minutes: int = 0

    def _load_data(self) -> None:
        """Load projects and tasks from storage."""
        projects_file = self.storage_path / "projects.json"
        tasks_file = self.storage_path / "tasks.json"

        # Load projects
        if projects_file.exists():
            try:
                with open(projects_file, "r") as f:
                    data = json.load(f)
                    self.projects = [Project.from_dict(p) for p in data]
            except Exception as e:
                print(f"Warning: Could not load projects: {e}")
                self.projects = []

        # Load tasks
        if tasks_file.exists():
            try:
                with open(tasks_file, "r") as f:
                    data = json.load(f)
                    self.tasks = [Task.from_dict(t) for t in data]
            except Exception as e:
                print(f"Warning: Could not load tasks: {e}")
                self.tasks = []

    def _save_data(self) -> None:
        """Save projects and tasks to storage."""
        projects_file = self.storage_path / "projects.json"
        tasks_file = self.storage_path / "tasks.json"

        try:
            with open(projects_file, "w") as f:
                json.dump([p.to_dict() for p in self.projects], f, indent=2)

            with open(tasks_file, "w") as f:
                json.dump([t.to_dict() for t in self.tasks], f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save data: {e}")

    # === Cognitive State Management ===

    def needs_daily_checkin(self) -> bool:
        """Check if a daily cognitive check-in is needed."""
        return self.cognitive_manager.needs_checkin()

    def get_checkin_prompt(self) -> str:
        """Get the daily check-in prompt."""
        return self.cognitive_manager.create_checkin_prompt()

    def record_checkin(self, checkin_data: dict) -> CognitiveState:
        """
        Record a daily check-in.

        Args:
            checkin_data: Dictionary with check-in responses

        Returns:
            Created CognitiveState
        """
        state = self.cognitive_manager.parse_checkin_response(checkin_data)
        return state

    def get_current_cognitive_state(self) -> Optional[CognitiveState]:
        """Get current cognitive state."""
        return self.cognitive_manager.get_current_state()

    # === Project & Task Management ===

    async def create_project_from_description(
        self, description: str
    ) -> tuple[Project, list[Task]]:
        """
        Create a new project by decomposing a description.

        Args:
            description: Natural language project description

        Returns:
            Tuple of (Project, list of Tasks)
        """
        cognitive_state = self.get_current_cognitive_state()
        project, tasks = await self.task_decomposer.decompose_project(
            description, cognitive_state
        )

        # Store the project and tasks
        self.projects.append(project)
        self.tasks.extend(tasks)
        self._save_data()

        return project, tasks

    async def add_task_to_project(
        self, project_id: str, task_description: str
    ) -> Optional[Task]:
        """
        Add a new task to an existing project.

        Args:
            project_id: ID of the project
            task_description: Description of the new task

        Returns:
            Created task or None if project not found
        """
        project = self.get_project(project_id)
        if not project:
            return None

        # Create a simple task (could also use decomposer for complex descriptions)
        task = Task(
            title=task_description[:50],
            description=task_description,
            parent_project_id=project_id,
        )

        self.tasks.append(task)
        project.task_ids.append(task.id)
        self._save_data()

        return task

    def get_project(self, project_id: str) -> Optional[Project]:
        """Get a project by ID."""
        for project in self.projects:
            if project.id == project_id:
                return project
        return None

    def get_task(self, task_id: str) -> Optional[Task]:
        """Get a task by ID."""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def get_tasks_for_project(self, project_id: str) -> list[Task]:
        """Get all tasks for a project."""
        return [t for t in self.tasks if t.parent_project_id == project_id]

    def mark_task_complete(self, task_id: str) -> bool:
        """
        Mark a task as completed.

        Args:
            task_id: ID of the task to complete

        Returns:
            True if successful
        """
        task = self.get_task(task_id)
        if not task:
            return False

        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.now()
        self.current_session_tasks_completed += 1

        # Update project status if all tasks complete
        if task.parent_project_id:
            project_tasks = self.get_tasks_for_project(task.parent_project_id)
            if all(t.status == TaskStatus.COMPLETED for t in project_tasks):
                project = self.get_project(task.parent_project_id)
                if project:
                    project.status = TaskStatus.COMPLETED
                    project.completed_at = datetime.now()

        self._save_data()
        return True

    # === Prioritization & Recommendations ===

    def get_recommended_tasks(
        self, time_available: int = 30, project_id: Optional[str] = None
    ) -> list[Task]:
        """
        Get recommended tasks for current session.

        Args:
            time_available: Minutes available for work
            project_id: Optional project ID to filter tasks

        Returns:
            List of recommended tasks
        """
        cognitive_state = self.get_current_cognitive_state()
        if not cognitive_state:
            # If no check-in done, use default medium state
            cognitive_state = CognitiveState()

        # Filter tasks
        available_tasks = [
            t for t in self.tasks if t.status == TaskStatus.PENDING
        ]

        if project_id:
            available_tasks = [
                t for t in available_tasks if t.parent_project_id == project_id
            ]

        # Get completed task IDs
        completed_ids = {t.id for t in self.tasks if t.status == TaskStatus.COMPLETED}

        # Get recommendations
        recommended = self.priority_manager.get_recommended_tasks(
            available_tasks, cognitive_state, completed_ids, time_available
        )

        return recommended

    async def suggest_next_task(self) -> Optional[Task]:
        """
        Get AI-powered suggestion for next task.

        Returns:
            Suggested task or None
        """
        cognitive_state = self.get_current_cognitive_state()
        if not cognitive_state:
            cognitive_state = CognitiveState()

        available_tasks = [
            t for t in self.tasks
            if t.status == TaskStatus.PENDING
        ]
        completed_tasks = [
            t for t in self.tasks
            if t.status == TaskStatus.COMPLETED
        ]

        if not available_tasks:
            return None

        suggested = await self.task_decomposer.suggest_next_task(
            available_tasks, cognitive_state, completed_tasks
        )

        return suggested

    def check_break_recommendation(self) -> dict:
        """
        Check if a break is recommended.

        Returns:
            Dictionary with break recommendation
        """
        cognitive_state = self.get_current_cognitive_state()
        if not cognitive_state:
            cognitive_state = CognitiveState()

        return self.priority_manager.suggest_break(
            self.current_session_tasks_completed,
            self.current_session_minutes,
            cognitive_state,
        )

    # === Apple Notes Integration ===

    async def import_from_apple_notes(
        self, note_name: str
    ) -> Optional[tuple[Project, list[Task]]]:
        """
        Import a project from Apple Notes.

        Args:
            note_name: Name of the note to import

        Returns:
            Tuple of (Project, Tasks) or None
        """
        result = await self.apple_notes.convert_note_to_project(note_name)
        if result:
            project, tasks = result
            self.projects.append(project)
            self.tasks.extend(tasks)
            self._save_data()
        return result

    async def sync_all_notes(self) -> list[tuple[Project, list[Task]]]:
        """
        Sync all Apple Notes to projects.

        Returns:
            List of (Project, Tasks) tuples
        """
        results = await self.apple_notes.sync_notes_to_tasks()
        for project, tasks in results:
            self.projects.append(project)
            self.tasks.extend(tasks)
        self._save_data()
        return results

    def export_to_apple_notes(self, project_id: str) -> bool:
        """
        Export a project to Apple Notes.

        Args:
            project_id: ID of project to export

        Returns:
            True if successful
        """
        project = self.get_project(project_id)
        if not project:
            return False

        tasks = self.get_tasks_for_project(project_id)
        return self.apple_notes.create_note_from_project(project, tasks)

    # === Session Management ===

    def start_work_session(self) -> None:
        """Start a new work session."""
        self.current_session_start = datetime.now()
        self.current_session_tasks_completed = 0
        self.current_session_minutes = 0

    def end_work_session(self) -> dict:
        """
        End work session and get summary.

        Returns:
            Dictionary with session summary
        """
        if self.current_session_start:
            duration = (datetime.now() - self.current_session_start).seconds // 60
        else:
            duration = 0

        summary = {
            "duration_minutes": duration,
            "tasks_completed": self.current_session_tasks_completed,
            "session_start": self.current_session_start.isoformat()
            if self.current_session_start
            else None,
        }

        # Reset session
        self.current_session_start = None
        self.current_session_tasks_completed = 0
        self.current_session_minutes = 0

        return summary

    # === Reporting & Analytics ===

    def get_project_summary(self, project_id: str) -> Optional[dict]:
        """
        Get summary of a project.

        Args:
            project_id: Project ID

        Returns:
            Dictionary with project summary
        """
        project = self.get_project(project_id)
        if not project:
            return None

        tasks = self.get_tasks_for_project(project_id)
        completion_pct = project.get_completion_percentage(tasks)

        cognitive_state = self.get_current_cognitive_state()
        if cognitive_state:
            timeline = self.priority_manager.estimate_project_timeline(
                [t for t in tasks if t.status == TaskStatus.PENDING],
                cognitive_state,
            )
        else:
            timeline = None

        return {
            "project": project.to_dict(),
            "total_tasks": len(tasks),
            "completed_tasks": sum(1 for t in tasks if t.status == TaskStatus.COMPLETED),
            "pending_tasks": sum(1 for t in tasks if t.status == TaskStatus.PENDING),
            "completion_percentage": completion_pct,
            "estimated_timeline": timeline,
        }

    def get_daily_summary(self) -> dict:
        """
        Get summary of today's progress.

        Returns:
            Dictionary with daily summary
        """
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

        completed_today = [
            t for t in self.tasks
            if t.completed_at and t.completed_at >= today_start
        ]

        cognitive_state = self.get_current_cognitive_state()

        return {
            "date": datetime.now().date().isoformat(),
            "cognitive_state": cognitive_state.to_dict() if cognitive_state else None,
            "tasks_completed": len(completed_today),
            "total_pending_tasks": sum(1 for t in self.tasks if t.status == TaskStatus.PENDING),
            "completed_task_details": [
                {
                    "title": t.title,
                    "energy_cost": t.energy_cost.value,
                    "actual_minutes": t.actual_minutes or t.estimated_minutes,
                }
                for t in completed_today
            ],
        }
