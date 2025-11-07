"""Dynamic priority management for task scheduling."""

from datetime import datetime, timedelta
from typing import Optional
import math

from .task_models import Task, EnergyCost
from .cognitive_state import CognitiveState


class PriorityManager:
    """
    Manages dynamic task prioritization based on multiple factors:
    - Cognitive capacity and energy levels
    - Deadlines and urgency
    - Task dependencies
    - Energy cost matching
    - Momentum building (starting with small wins)
    """

    def __init__(self):
        """Initialize priority manager."""
        pass

    def calculate_priority_score(
        self,
        task: Task,
        cognitive_state: Optional[CognitiveState] = None,
        completed_task_ids: Optional[set[str]] = None,
    ) -> float:
        """
        Calculate a priority score for a task (0-100, higher is more urgent).

        Args:
            task: The task to score
            cognitive_state: Current cognitive capacity
            completed_task_ids: Set of completed task IDs for dependency checking

        Returns:
            Priority score (0-100)
        """
        if completed_task_ids is None:
            completed_task_ids = set()

        score = 50.0  # Base score

        # Factor 1: Deadline urgency (0-30 points)
        if task.deadline:
            days_until_deadline = (task.deadline - datetime.now()).total_seconds() / 86400
            if days_until_deadline < 0:
                score += 30  # Overdue
            elif days_until_deadline < 1:
                score += 25  # Due today
            elif days_until_deadline < 3:
                score += 20  # Due within 3 days
            elif days_until_deadline < 7:
                score += 15  # Due within a week
            elif days_until_deadline < 14:
                score += 10  # Due within 2 weeks

        # Factor 2: Energy cost matching (0-20 points)
        if cognitive_state:
            capacity = cognitive_state.get_task_capacity()
            max_recommended = cognitive_state.get_recommended_max_task_duration()

            # Reward tasks that match current capacity
            if task.estimated_minutes <= max_recommended:
                score += 10

            # Reward tasks that fit energy level
            if task.energy_cost == EnergyCost.LOW:
                if cognitive_state.energy_level < 5:
                    score += 10  # Low energy? Do low-cost tasks
            elif task.energy_cost == EnergyCost.MEDIUM:
                if 4 <= cognitive_state.energy_level <= 7:
                    score += 10  # Medium energy? Do medium tasks
            elif task.energy_cost == EnergyCost.HIGH:
                if cognitive_state.energy_level >= 7:
                    score += 10  # High energy? Do high-value tasks
                else:
                    score -= 15  # Low energy? Avoid high-cost tasks

        # Factor 3: Dependencies (0-15 points)
        # Tasks that are blockers for other tasks get priority
        ready = task.is_ready(completed_task_ids)
        if ready:
            score += 15
        else:
            score -= 20  # Penalize tasks with unmet dependencies

        # Factor 4: Task age (-10 to +10 points)
        # Slightly prioritize older tasks to prevent perpetual postponement
        days_old = (datetime.now() - task.created_at).total_seconds() / 86400
        age_bonus = min(10, days_old * 2)
        score += age_bonus

        # Factor 5: Momentum building (0-15 points)
        # Short, low-energy tasks get a boost when energy is low
        if cognitive_state and cognitive_state.energy_level < 5:
            if task.energy_cost == EnergyCost.LOW and task.estimated_minutes <= 5:
                score += 15  # Quick win to build momentum

        # Clamp score to 0-100 range
        return max(0.0, min(100.0, score))

    def prioritize_tasks(
        self,
        tasks: list[Task],
        cognitive_state: Optional[CognitiveState] = None,
        completed_task_ids: Optional[set[str]] = None,
    ) -> list[Task]:
        """
        Prioritize a list of tasks based on multiple factors.

        Args:
            tasks: List of tasks to prioritize
            cognitive_state: Current cognitive capacity
            completed_task_ids: Set of completed task IDs

        Returns:
            List of tasks sorted by priority (highest first)
        """
        if completed_task_ids is None:
            completed_task_ids = set()

        # Calculate scores for all tasks
        scored_tasks = []
        for task in tasks:
            score = self.calculate_priority_score(
                task, cognitive_state, completed_task_ids
            )
            scored_tasks.append((score, task))

        # Sort by score (descending)
        scored_tasks.sort(key=lambda x: x[0], reverse=True)

        # Update priority scores on tasks
        for score, task in scored_tasks:
            task.priority_score = score

        return [task for _, task in scored_tasks]

    def get_recommended_tasks(
        self,
        tasks: list[Task],
        cognitive_state: CognitiveState,
        completed_task_ids: set[str],
        time_available: int = 30,
    ) -> list[Task]:
        """
        Get a recommended list of tasks for a work session.

        Args:
            tasks: Available tasks
            cognitive_state: Current cognitive state
            completed_task_ids: Already completed task IDs
            time_available: Available time in minutes

        Returns:
            Recommended tasks that fit the time and energy budget
        """
        # Filter to ready tasks only
        ready_tasks = [t for t in tasks if t.is_ready(completed_task_ids)]

        # Prioritize
        prioritized = self.prioritize_tasks(
            ready_tasks, cognitive_state, completed_task_ids
        )

        # Build a schedule that fits time and energy constraints
        capacity = cognitive_state.get_task_capacity()
        max_duration = cognitive_state.get_recommended_max_task_duration()

        recommended = []
        time_used = 0
        energy_used = {
            EnergyCost.LOW: 0,
            EnergyCost.MEDIUM: 0,
            EnergyCost.HIGH: 0,
        }

        for task in prioritized:
            # Check if we have time
            if time_used + task.estimated_minutes > time_available:
                continue

            # Check if task duration fits our max focus time
            if task.estimated_minutes > max_duration:
                continue

            # Check if we have energy capacity
            if energy_used[task.energy_cost] >= capacity[task.energy_cost]:
                continue

            # Add task to recommendations
            recommended.append(task)
            time_used += task.estimated_minutes
            energy_used[task.energy_cost] += 1

            # Stop if we've filled the time
            if time_used >= time_available * 0.9:  # 90% threshold
                break

        return recommended

    def suggest_break(
        self,
        tasks_completed: int,
        minutes_worked: int,
        cognitive_state: CognitiveState,
    ) -> dict[str, any]:
        """
        Suggest when and how long to take a break.

        Args:
            tasks_completed: Number of tasks completed in current session
            minutes_worked: Total minutes worked
            cognitive_state: Current cognitive state

        Returns:
            Dictionary with break recommendation
        """
        # Base break suggestions on burnout level
        if cognitive_state.burnout_level.value == "critical":
            return {
                "should_break": True,
                "duration_minutes": 30,
                "reason": "Critical burnout level - extended break recommended",
                "activity": "Rest, hydrate, or take a short walk",
            }

        if cognitive_state.burnout_level.value == "high":
            # Suggest break every 15-20 minutes
            if minutes_worked >= 15:
                return {
                    "should_break": True,
                    "duration_minutes": 10,
                    "reason": "High burnout - frequent short breaks needed",
                    "activity": "Stretch, deep breathing, or quick snack",
                }

        if cognitive_state.burnout_level.value == "medium":
            # Suggest break every 25-30 minutes (Pomodoro-ish)
            if minutes_worked >= 25:
                return {
                    "should_break": True,
                    "duration_minutes": 5,
                    "reason": "Standard work interval complete",
                    "activity": "Quick stretch or eye rest",
                }

        if cognitive_state.burnout_level.value == "low":
            # Can work longer intervals
            if minutes_worked >= 45:
                return {
                    "should_break": True,
                    "duration_minutes": 10,
                    "reason": "Extended focus period complete",
                    "activity": "Walk, snack, or change of scenery",
                }

        # Also suggest breaks based on task count
        if tasks_completed >= 3:
            return {
                "should_break": True,
                "duration_minutes": 5,
                "reason": "Good progress made - reward yourself with a break",
                "activity": "Celebrate your wins!",
            }

        return {
            "should_break": False,
            "duration_minutes": 0,
            "reason": "Keep going, you're doing great!",
            "activity": None,
        }

    def estimate_project_timeline(
        self,
        tasks: list[Task],
        cognitive_state: CognitiveState,
        available_hours_per_day: int = 4,
    ) -> dict[str, any]:
        """
        Estimate how long a project will take given current capacity.

        Args:
            tasks: All tasks in the project
            cognitive_state: Current cognitive capacity
            available_hours_per_day: Hours available for work per day

        Returns:
            Dictionary with timeline estimation
        """
        capacity = cognitive_state.get_task_capacity()

        # Calculate total time needed per energy level
        total_time = {
            EnergyCost.LOW: 0,
            EnergyCost.MEDIUM: 0,
            EnergyCost.HIGH: 0,
        }

        for task in tasks:
            total_time[task.energy_cost] += task.estimated_minutes

        # Estimate days needed based on capacity
        days_needed = 0
        for energy_cost, minutes in total_time.items():
            tasks_of_type = math.ceil(minutes / 10)  # Assuming avg 10 min/task
            daily_capacity = capacity[energy_cost]
            if daily_capacity > 0:
                days_for_type = math.ceil(tasks_of_type / daily_capacity)
                days_needed = max(days_needed, days_for_type)

        # Account for dependencies and sequential tasks
        # Add 20% buffer for dependencies
        days_needed = int(days_needed * 1.2)

        # Calculate total hours
        total_hours = sum(total_time.values()) / 60

        return {
            "estimated_days": days_needed,
            "total_hours": round(total_hours, 1),
            "breakdown": {
                "low_energy_minutes": total_time[EnergyCost.LOW],
                "medium_energy_minutes": total_time[EnergyCost.MEDIUM],
                "high_energy_minutes": total_time[EnergyCost.HIGH],
            },
            "daily_capacity": {
                "low": capacity[EnergyCost.LOW],
                "medium": capacity[EnergyCost.MEDIUM],
                "high": capacity[EnergyCost.HIGH],
            },
            "note": "Estimate based on current cognitive state. May vary with daily capacity.",
        }
