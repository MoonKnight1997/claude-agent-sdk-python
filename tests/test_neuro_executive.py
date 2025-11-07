"""Tests for NeuroExecutive Coordinator components."""

import pytest
from datetime import datetime, timedelta, date
from pathlib import Path
import tempfile

from claude_agent_sdk.neuro_executive import (
    NeuroExecutiveCoordinator,
    CognitiveState,
    CognitiveStateManager,
    Task,
    Project,
    TaskStatus,
    EnergyCost,
    BurnoutLevel,
    PriorityManager,
)


class TestCognitiveState:
    """Tests for CognitiveState."""

    def test_default_cognitive_state(self):
        """Test default cognitive state creation."""
        state = CognitiveState()
        assert state.burnout_level == BurnoutLevel.MEDIUM
        assert state.energy_level == 5
        assert state.medication_taken is False

    def test_task_capacity_calculation(self):
        """Test task capacity calculation based on state."""
        # Low burnout, medicated
        state = CognitiveState(
            burnout_level=BurnoutLevel.LOW,
            medication_taken=True,
            hours_slept=8.0,
            energy_level=8,
        )
        capacity = state.get_task_capacity()

        assert capacity[EnergyCost.LOW] > 0
        assert capacity[EnergyCost.MEDIUM] > 0
        assert capacity[EnergyCost.HIGH] > 0

        # High burnout should reduce capacity
        state_high = CognitiveState(
            burnout_level=BurnoutLevel.HIGH,
            medication_taken=False,
            hours_slept=4.0,
            energy_level=3,
        )
        capacity_high = state_high.get_task_capacity()

        assert capacity_high[EnergyCost.LOW] < capacity[EnergyCost.LOW]
        assert capacity_high[EnergyCost.HIGH] < capacity[EnergyCost.HIGH]

    def test_recommended_max_duration(self):
        """Test recommended max task duration."""
        state_low = CognitiveState(burnout_level=BurnoutLevel.LOW)
        state_critical = CognitiveState(burnout_level=BurnoutLevel.CRITICAL)

        assert state_low.get_recommended_max_task_duration() > state_critical.get_recommended_max_task_duration()

    def test_to_dict_and_from_dict(self):
        """Test serialization and deserialization."""
        state = CognitiveState(
            burnout_level=BurnoutLevel.HIGH,
            medication_taken=True,
            hours_slept=6.5,
            energy_level=4,
            notes="Test note",
        )

        data = state.to_dict()
        restored = CognitiveState.from_dict(data)

        assert restored.burnout_level == state.burnout_level
        assert restored.medication_taken == state.medication_taken
        assert restored.hours_slept == state.hours_slept
        assert restored.energy_level == state.energy_level
        assert restored.notes == state.notes


class TestCognitiveStateManager:
    """Tests for CognitiveStateManager."""

    def test_manager_initialization(self):
        """Test manager initialization."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_path = Path(tmpdir) / "cognitive_state.json"
            manager = CognitiveStateManager(storage_path)
            assert manager.storage_path == storage_path
            assert len(manager.history) == 0

    def test_record_and_retrieve_state(self):
        """Test recording and retrieving states."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_path = Path(tmpdir) / "cognitive_state.json"
            manager = CognitiveStateManager(storage_path)

            state = CognitiveState(burnout_level=BurnoutLevel.LOW)
            manager.record_state(state)

            retrieved = manager.get_current_state()
            assert retrieved is not None
            assert retrieved.burnout_level == BurnoutLevel.LOW

    def test_needs_checkin(self):
        """Test checkin need detection."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_path = Path(tmpdir) / "cognitive_state.json"
            manager = CognitiveStateManager(storage_path)

            # Should need checkin initially
            assert manager.needs_checkin() is True

            # After recording, should not need
            state = CognitiveState()
            manager.record_state(state)
            assert manager.needs_checkin() is False

    def test_parse_checkin_response(self):
        """Test parsing checkin responses."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_path = Path(tmpdir) / "cognitive_state.json"
            manager = CognitiveStateManager(storage_path)

            response = {
                "burnout_level": "high",
                "medication_taken": True,
                "hours_slept": 7,
                "energy_level": 6,
                "notes": "Feeling tired",
            }

            state = manager.parse_checkin_response(response)
            assert state.burnout_level == BurnoutLevel.HIGH
            assert state.medication_taken is True
            assert state.hours_slept == 7


class TestTask:
    """Tests for Task model."""

    def test_task_creation(self):
        """Test basic task creation."""
        task = Task(
            title="Test Task",
            description="Test description",
            estimated_minutes=10,
            energy_cost=EnergyCost.MEDIUM,
        )

        assert task.title == "Test Task"
        assert task.status == TaskStatus.PENDING
        assert task.energy_cost == EnergyCost.MEDIUM

    def test_task_is_ready(self):
        """Test dependency checking."""
        task1 = Task(title="Task 1")
        task2 = Task(title="Task 2", dependencies=[task1.id])

        # Task2 not ready if task1 not completed
        assert task2.is_ready(set()) is False

        # Task2 ready if task1 completed
        assert task2.is_ready({task1.id}) is True

    def test_task_serialization(self):
        """Test task to_dict and from_dict."""
        task = Task(
            title="Test",
            description="Description",
            estimated_minutes=5,
            energy_cost=EnergyCost.LOW,
        )

        data = task.to_dict()
        restored = Task.from_dict(data)

        assert restored.title == task.title
        assert restored.energy_cost == task.energy_cost
        assert restored.estimated_minutes == task.estimated_minutes


class TestProject:
    """Tests for Project model."""

    def test_project_creation(self):
        """Test project creation."""
        project = Project(
            title="Test Project",
            description="Test description",
            goal="Complete the test",
        )

        assert project.title == "Test Project"
        assert project.status == TaskStatus.PENDING
        assert len(project.task_ids) == 0

    def test_completion_percentage(self):
        """Test completion percentage calculation."""
        project = Project(title="Test Project")

        task1 = Task(title="Task 1", parent_project_id=project.id, status=TaskStatus.COMPLETED)
        task2 = Task(title="Task 2", parent_project_id=project.id, status=TaskStatus.PENDING)
        task3 = Task(title="Task 3", parent_project_id=project.id, status=TaskStatus.COMPLETED)

        project.task_ids = [task1.id, task2.id, task3.id]
        tasks = [task1, task2, task3]

        completion = project.get_completion_percentage(tasks)
        assert completion == pytest.approx(66.67, rel=0.1)


class TestPriorityManager:
    """Tests for PriorityManager."""

    def test_priority_score_calculation(self):
        """Test priority score calculation."""
        manager = PriorityManager()
        cognitive_state = CognitiveState(energy_level=5)

        # Task with deadline soon should have higher priority
        task_urgent = Task(
            title="Urgent",
            deadline=datetime.now() + timedelta(hours=12),
            energy_cost=EnergyCost.LOW,
        )

        task_future = Task(
            title="Future",
            deadline=datetime.now() + timedelta(days=30),
            energy_cost=EnergyCost.LOW,
        )

        score_urgent = manager.calculate_priority_score(
            task_urgent, cognitive_state, set()
        )
        score_future = manager.calculate_priority_score(
            task_future, cognitive_state, set()
        )

        assert score_urgent > score_future

    def test_prioritize_tasks(self):
        """Test task prioritization."""
        manager = PriorityManager()
        cognitive_state = CognitiveState(energy_level=6)

        tasks = [
            Task(title="Low priority", energy_cost=EnergyCost.HIGH),
            Task(
                title="High priority",
                deadline=datetime.now() + timedelta(hours=6),
                energy_cost=EnergyCost.LOW,
            ),
            Task(title="Medium priority", energy_cost=EnergyCost.MEDIUM),
        ]

        prioritized = manager.prioritize_tasks(tasks, cognitive_state, set())

        # High priority task should be first
        assert prioritized[0].title == "High priority"

    def test_get_recommended_tasks(self):
        """Test recommended tasks for session."""
        manager = PriorityManager()
        cognitive_state = CognitiveState(
            burnout_level=BurnoutLevel.MEDIUM,
            energy_level=5,
        )

        tasks = [
            Task(title="Task 1", estimated_minutes=10, energy_cost=EnergyCost.LOW),
            Task(title="Task 2", estimated_minutes=15, energy_cost=EnergyCost.MEDIUM),
            Task(title="Task 3", estimated_minutes=5, energy_cost=EnergyCost.LOW),
            Task(title="Task 4", estimated_minutes=30, energy_cost=EnergyCost.HIGH),
        ]

        recommended = manager.get_recommended_tasks(
            tasks, cognitive_state, set(), time_available=30
        )

        # Should recommend tasks that fit time budget
        total_time = sum(t.estimated_minutes for t in recommended)
        assert total_time <= 30

    def test_suggest_break(self):
        """Test break suggestion."""
        manager = PriorityManager()

        # High burnout should suggest break quickly
        state_high = CognitiveState(burnout_level=BurnoutLevel.HIGH)
        break_rec = manager.suggest_break(0, 20, state_high)
        assert break_rec["should_break"] is True

        # Low burnout can work longer
        state_low = CognitiveState(burnout_level=BurnoutLevel.LOW)
        break_rec = manager.suggest_break(0, 20, state_low)
        assert break_rec["should_break"] is False


class TestNeuroExecutiveCoordinator:
    """Tests for NeuroExecutiveCoordinator."""

    def test_coordinator_initialization(self):
        """Test coordinator initialization."""
        with tempfile.TemporaryDirectory() as tmpdir:
            coordinator = NeuroExecutiveCoordinator(storage_path=Path(tmpdir))
            assert coordinator.storage_path == Path(tmpdir)
            assert len(coordinator.projects) == 0
            assert len(coordinator.tasks) == 0

    def test_needs_checkin(self):
        """Test checkin need detection."""
        with tempfile.TemporaryDirectory() as tmpdir:
            coordinator = NeuroExecutiveCoordinator(storage_path=Path(tmpdir))
            assert coordinator.needs_daily_checkin() is True

    def test_record_checkin(self):
        """Test recording check-in."""
        with tempfile.TemporaryDirectory() as tmpdir:
            coordinator = NeuroExecutiveCoordinator(storage_path=Path(tmpdir))

            checkin_data = {
                "burnout_level": "low",
                "medication_taken": True,
                "hours_slept": 8,
                "energy_level": 7,
            }

            state = coordinator.record_checkin(checkin_data)
            assert state.burnout_level == BurnoutLevel.LOW
            assert coordinator.needs_daily_checkin() is False

    def test_add_task_to_project(self):
        """Test adding tasks to projects."""
        with tempfile.TemporaryDirectory() as tmpdir:
            coordinator = NeuroExecutiveCoordinator(storage_path=Path(tmpdir))

            # Create a project manually
            project = Project(title="Test Project")
            coordinator.projects.append(project)
            coordinator._save_data()

            # Add task
            task = asyncio.run(
                coordinator.add_task_to_project(project.id, "Test task description")
            )

            assert task is not None
            assert task.parent_project_id == project.id
            assert task.id in project.task_ids

    def test_mark_task_complete(self):
        """Test marking tasks complete."""
        with tempfile.TemporaryDirectory() as tmpdir:
            coordinator = NeuroExecutiveCoordinator(storage_path=Path(tmpdir))

            task = Task(title="Test Task")
            coordinator.tasks.append(task)

            success = coordinator.mark_task_complete(task.id)
            assert success is True
            assert task.status == TaskStatus.COMPLETED
            assert task.completed_at is not None

    def test_get_recommended_tasks(self):
        """Test getting recommended tasks."""
        with tempfile.TemporaryDirectory() as tmpdir:
            coordinator = NeuroExecutiveCoordinator(storage_path=Path(tmpdir))

            # Add some tasks
            coordinator.tasks = [
                Task(title="Task 1", estimated_minutes=10, energy_cost=EnergyCost.LOW),
                Task(title="Task 2", estimated_minutes=15, energy_cost=EnergyCost.MEDIUM),
            ]

            # Record checkin
            coordinator.record_checkin({
                "burnout_level": "medium",
                "medication_taken": True,
                "energy_level": 6,
            })

            recommended = coordinator.get_recommended_tasks(time_available=30)
            assert len(recommended) > 0

    def test_session_management(self):
        """Test work session management."""
        with tempfile.TemporaryDirectory() as tmpdir:
            coordinator = NeuroExecutiveCoordinator(storage_path=Path(tmpdir))

            coordinator.start_work_session()
            assert coordinator.current_session_start is not None

            summary = coordinator.end_work_session()
            assert "duration_minutes" in summary
            assert coordinator.current_session_start is None


# Import asyncio for async test helpers
import asyncio

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
