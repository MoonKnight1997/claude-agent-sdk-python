"""Cognitive state assessment and management for executive function support."""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional
import json
from pathlib import Path

from .task_models import BurnoutLevel, EnergyCost


@dataclass
class CognitiveState:
    """Represents current cognitive capacity and state."""

    date: date = field(default_factory=date.today)
    burnout_level: BurnoutLevel = BurnoutLevel.MEDIUM
    medication_taken: bool = False
    hours_slept: Optional[float] = None
    energy_level: int = 5  # 1-10 scale
    max_focus_minutes: int = 20  # Estimated max continuous focus time
    stress_level: int = 5  # 1-10 scale
    sensory_overwhelm: bool = False
    notes: str = ""
    timestamp: datetime = field(default_factory=datetime.now)

    def get_task_capacity(self) -> dict[EnergyCost, int]:
        """
        Calculate how many tasks of each energy cost can be handled today.

        Returns:
            Dictionary mapping energy cost to max number of tasks
        """
        # Base capacity adjusted by burnout level
        capacity_multipliers = {
            BurnoutLevel.LOW: 1.5,
            BurnoutLevel.MEDIUM: 1.0,
            BurnoutLevel.HIGH: 0.5,
            BurnoutLevel.CRITICAL: 0.2,
        }

        multiplier = capacity_multipliers[self.burnout_level]

        # Medication can improve focus capacity
        if self.medication_taken:
            multiplier *= 1.3

        # Sleep impacts capacity
        if self.hours_slept:
            if self.hours_slept < 5:
                multiplier *= 0.7
            elif self.hours_slept > 7:
                multiplier *= 1.2

        # Sensory overwhelm significantly reduces capacity
        if self.sensory_overwhelm:
            multiplier *= 0.5

        # Base task counts per energy level
        base_capacity = {
            EnergyCost.LOW: int(8 * multiplier),
            EnergyCost.MEDIUM: int(4 * multiplier),
            EnergyCost.HIGH: int(2 * multiplier),
        }

        # Ensure at least 1 task can be done (unless critical burnout)
        if self.burnout_level != BurnoutLevel.CRITICAL:
            for cost in base_capacity:
                base_capacity[cost] = max(1, base_capacity[cost])

        return base_capacity

    def get_recommended_max_task_duration(self) -> int:
        """Get recommended maximum task duration in minutes."""
        base_duration = self.max_focus_minutes

        if self.burnout_level == BurnoutLevel.CRITICAL:
            return min(base_duration, 5)
        elif self.burnout_level == BurnoutLevel.HIGH:
            return min(base_duration, 10)
        elif self.burnout_level == BurnoutLevel.MEDIUM:
            return min(base_duration, 15)
        else:
            return min(base_duration, 25)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "date": self.date.isoformat(),
            "burnout_level": self.burnout_level.value,
            "medication_taken": self.medication_taken,
            "hours_slept": self.hours_slept,
            "energy_level": self.energy_level,
            "max_focus_minutes": self.max_focus_minutes,
            "stress_level": self.stress_level,
            "sensory_overwhelm": self.sensory_overwhelm,
            "notes": self.notes,
            "timestamp": self.timestamp.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CognitiveState":
        """Create from dictionary."""
        return cls(
            date=date.fromisoformat(data["date"]) if data.get("date") else date.today(),
            burnout_level=BurnoutLevel(data.get("burnout_level", "medium")),
            medication_taken=data.get("medication_taken", False),
            hours_slept=data.get("hours_slept"),
            energy_level=data.get("energy_level", 5),
            max_focus_minutes=data.get("max_focus_minutes", 20),
            stress_level=data.get("stress_level", 5),
            sensory_overwhelm=data.get("sensory_overwhelm", False),
            notes=data.get("notes", ""),
            timestamp=datetime.fromisoformat(data["timestamp"])
            if data.get("timestamp")
            else datetime.now(),
        )


class CognitiveStateManager:
    """Manages cognitive state tracking and daily check-ins."""

    def __init__(self, storage_path: Optional[Path] = None):
        """
        Initialize cognitive state manager.

        Args:
            storage_path: Path to store cognitive state history.
                         Defaults to ~/.neuro_executive/cognitive_state.json
        """
        if storage_path is None:
            storage_path = Path.home() / ".neuro_executive" / "cognitive_state.json"

        self.storage_path = storage_path
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.history: list[CognitiveState] = []
        self._load_history()

    def _load_history(self) -> None:
        """Load cognitive state history from storage."""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, "r") as f:
                    data = json.load(f)
                    self.history = [
                        CognitiveState.from_dict(entry) for entry in data
                    ]
            except Exception as e:
                print(f"Warning: Could not load cognitive state history: {e}")
                self.history = []

    def _save_history(self) -> None:
        """Save cognitive state history to storage."""
        try:
            with open(self.storage_path, "w") as f:
                json.dump([state.to_dict() for state in self.history], f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save cognitive state history: {e}")

    def record_state(self, state: CognitiveState) -> None:
        """Record a new cognitive state."""
        self.history.append(state)
        self._save_history()

    def get_current_state(self) -> Optional[CognitiveState]:
        """Get the most recent cognitive state for today."""
        today = date.today()
        for state in reversed(self.history):
            if state.date == today:
                return state
        return None

    def get_state_for_date(self, target_date: date) -> Optional[CognitiveState]:
        """Get cognitive state for a specific date."""
        for state in reversed(self.history):
            if state.date == target_date:
                return state
        return None

    def get_recent_states(self, days: int = 7) -> list[CognitiveState]:
        """Get cognitive states from the last N days."""
        cutoff_date = date.today()
        recent = []
        for state in reversed(self.history):
            days_diff = (cutoff_date - state.date).days
            if days_diff <= days:
                recent.append(state)
        return list(reversed(recent))

    def get_average_burnout_level(self, days: int = 7) -> BurnoutLevel:
        """Calculate average burnout level over recent days."""
        recent = self.get_recent_states(days)
        if not recent:
            return BurnoutLevel.MEDIUM

        # Map burnout levels to numeric values
        level_values = {
            BurnoutLevel.LOW: 1,
            BurnoutLevel.MEDIUM: 2,
            BurnoutLevel.HIGH: 3,
            BurnoutLevel.CRITICAL: 4,
        }

        avg_value = sum(level_values[s.burnout_level] for s in recent) / len(recent)

        # Convert back to burnout level
        if avg_value <= 1.5:
            return BurnoutLevel.LOW
        elif avg_value <= 2.5:
            return BurnoutLevel.MEDIUM
        elif avg_value <= 3.5:
            return BurnoutLevel.HIGH
        else:
            return BurnoutLevel.CRITICAL

    def needs_checkin(self) -> bool:
        """Check if a daily check-in is needed."""
        current = self.get_current_state()
        return current is None

    def create_checkin_prompt(self) -> str:
        """Generate a brief check-in prompt."""
        return """
# Daily Cognitive Check-In

Quick check-in to adjust today's expectations (takes ~1 minute):

1. **Burnout Level** (low/medium/high/critical):
   - Low: Well-rested, high capacity
   - Medium: Some fatigue, typical capacity
   - High: Significant exhaustion, reduced capacity
   - Critical: Severe burnout, need rest

2. **Medication Status** (yes/no):
   - Have you taken your ADHD medication today?

3. **Sleep** (hours):
   - Approximately how many hours did you sleep?

4. **Energy Level** (1-10):
   - How would you rate your current energy?

5. **Sensory State** (yes/no):
   - Are you experiencing sensory overwhelm?

6. **Notes** (optional):
   - Anything else affecting your capacity today?
"""

    def parse_checkin_response(self, response: dict) -> CognitiveState:
        """
        Parse check-in response and create cognitive state.

        Args:
            response: Dictionary with keys matching the check-in questions

        Returns:
            CognitiveState object
        """
        burnout_str = str(response.get("burnout_level", "medium")).lower()
        if burnout_str in ["low", "l", "1"]:
            burnout = BurnoutLevel.LOW
        elif burnout_str in ["high", "h", "3"]:
            burnout = BurnoutLevel.HIGH
        elif burnout_str in ["critical", "c", "4"]:
            burnout = BurnoutLevel.CRITICAL
        else:
            burnout = BurnoutLevel.MEDIUM

        state = CognitiveState(
            burnout_level=burnout,
            medication_taken=response.get("medication_taken", False),
            hours_slept=response.get("hours_slept"),
            energy_level=int(response.get("energy_level", 5)),
            stress_level=int(response.get("stress_level", 5)),
            sensory_overwhelm=response.get("sensory_overwhelm", False),
            notes=response.get("notes", ""),
        )

        self.record_state(state)
        return state
