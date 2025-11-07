# NeuroExecutive Coordinator

**External Executive Function System for ADHD/ASD Support**

The NeuroExecutive Coordinator is an AI-powered agent designed to act as your external executive function system, helping manage task prioritization, project decomposition, and daily cognitive capacity tracking.

## 🎯 Purpose

This system addresses common challenges faced by individuals with ADHD, ASD, or executive dysfunction:

- **Executive Dysfunction**: Difficulty initiating tasks, planning, and organizing
- **Overwhelming Projects**: Large projects feel impossible to start
- **Inconsistent Energy**: Daily capacity varies based on burnout, medication, sleep
- **Task Management**: Existing systems don't adapt to cognitive state
- **Breaking Down Goals**: Struggle converting ideas into actionable steps

## ✨ Key Features

### 1. Daily Cognitive Capacity Assessment

Brief daily check-ins (~ 1 minute) to track:
- Burnout level (low/medium/high/critical)
- Medication status
- Sleep quality
- Energy levels
- Sensory overwhelm

The system automatically adjusts task recommendations based on your current capacity.

### 2. Intelligent Project Decomposition

Uses Claude AI to break down complex projects into:
- **5-10 minute micro-tasks** with clear boundaries
- **Unambiguous start points** (no more "where do I begin?")
- **Clear success criteria** (you'll know when you're done)
- **Energy cost labels** (low/medium/high cognitive load)
- **Dependency tracking** (what needs to happen first)

### 3. Dynamic Prioritization

Automatically re-prioritizes tasks based on:
- Current energy and burnout levels
- Deadline urgency
- Task dependencies
- Energy cost matching (low-energy tasks when tired)
- Momentum building (quick wins to get started)

### 4. Apple Notes Integration

Sync with your existing Apple Notes:
- Import projects from notes
- Extract actionable tasks automatically
- Export structured projects back to Notes
- Maintain bidirectional sync

### 5. Smart Break Management

Suggests breaks based on:
- Work duration
- Burnout level
- Tasks completed
- Cognitive load

## 📦 Installation

The NeuroExecutive Coordinator is part of the Claude Agent SDK:

```bash
pip install claude-agent-sdk
```

## 🚀 Quick Start

```python
import asyncio
from claude_agent_sdk.neuro_executive import NeuroExecutiveCoordinator

async def main():
    # Initialize coordinator
    coordinator = NeuroExecutiveCoordinator()

    # Daily check-in (if needed)
    if coordinator.needs_daily_checkin():
        checkin_data = {
            "burnout_level": "medium",
            "medication_taken": True,
            "hours_slept": 7,
            "energy_level": 6,
            "sensory_overwhelm": False,
        }
        coordinator.record_checkin(checkin_data)

    # Create a project from description
    project, tasks = await coordinator.create_project_from_description("""
        Build a habit tracking web app with React.
        Should track daily habits and show streaks.
        Keep it simple, just for personal use.
    """)

    print(f"Created {len(tasks)} micro-tasks!")

    # Get recommended tasks for your current state
    recommended = coordinator.get_recommended_tasks(time_available=30)

    print(f"Recommended for next 30 min:")
    for task in recommended[:3]:
        print(f"  - [{task.energy_cost.value}] {task.title}")
        print(f"    Start: {task.start_point}")

asyncio.run(main())
```

## 📚 Detailed Usage

### Daily Check-In Workflow

```python
from claude_agent_sdk.neuro_executive import NeuroExecutiveCoordinator

coordinator = NeuroExecutiveCoordinator()

# Get check-in prompt
if coordinator.needs_daily_checkin():
    prompt = coordinator.get_checkin_prompt()
    print(prompt)

    # Record check-in (values from user input)
    state = coordinator.record_checkin({
        "burnout_level": "medium",      # low/medium/high/critical
        "medication_taken": True,        # boolean
        "hours_slept": 7.5,             # float
        "energy_level": 6,              # 1-10
        "stress_level": 5,              # 1-10
        "sensory_overwhelm": False,     # boolean
        "notes": "Feeling okay today"   # optional string
    })

    # View capacity
    capacity = state.get_task_capacity()
    print(f"Can handle {capacity['medium']} medium-energy tasks today")
```

### Creating and Managing Projects

```python
# Create project from natural language
project, tasks = await coordinator.create_project_from_description(
    "Refactor the authentication system to use JWT tokens"
)

# View generated tasks
for task in tasks:
    print(f"{task.title}")
    print(f"  Start: {task.start_point}")
    print(f"  Success: {task.success_criteria}")
    print(f"  Duration: ~{task.estimated_minutes} min")
    print(f"  Energy: {task.energy_cost.value}")

# Add individual task to project
task = await coordinator.add_task_to_project(
    project.id,
    "Write unit tests for token validation"
)

# Mark task complete
coordinator.mark_task_complete(task.id)

# Get project summary
summary = coordinator.get_project_summary(project.id)
print(f"Progress: {summary['completion_percentage']}%")
print(f"Estimated time remaining: {summary['estimated_timeline']['estimated_days']} days")
```

### Getting Task Recommendations

```python
# Start work session
coordinator.start_work_session()

# Get AI-powered recommendation
suggested = await coordinator.suggest_next_task()
print(f"Claude suggests: {suggested.title}")
print(f"Because: matches your current energy level")

# Or get multiple recommendations
recommended = coordinator.get_recommended_tasks(
    time_available=30,  # minutes
    project_id=project.id  # optional: filter by project
)

# Work on tasks...
for task in recommended:
    print(f"Working on: {task.title}")
    # ... user works on task ...
    coordinator.mark_task_complete(task.id)

    # Check if break needed
    break_rec = coordinator.check_break_recommendation()
    if break_rec["should_break"]:
        print(f"Take a {break_rec['duration_minutes']} min break!")
        print(f"Activity: {break_rec['activity']}")

# End session
summary = coordinator.end_work_session()
print(f"Session: {summary['duration_minutes']} min, {summary['tasks_completed']} tasks")
```

### Apple Notes Integration

```python
# Import project from Apple Notes (macOS only)
project, tasks = await coordinator.import_from_apple_notes("My Project Ideas")

# Sync all notes
projects = await coordinator.sync_all_notes()
print(f"Imported {len(projects)} projects from Apple Notes")

# Export project to Apple Notes
coordinator.export_to_apple_notes(project.id)
```

## 🏗️ Architecture

### Components

1. **CognitiveStateManager**
   - Tracks daily cognitive capacity
   - Stores historical data
   - Calculates task capacity limits

2. **TaskDecomposer**
   - Uses Claude AI to break down projects
   - Creates ADHD-friendly micro-tasks
   - Suggests task refinements

3. **PriorityManager**
   - Dynamic task prioritization
   - Energy-aware scheduling
   - Break recommendations
   - Timeline estimation

4. **AppleNotesConnector**
   - Reads from Notes.app via AppleScript
   - Extracts actionable items
   - Syncs bidirectionally

5. **NeuroExecutiveCoordinator**
   - Main orchestrator
   - Coordinates all components
   - Manages persistence
   - Session tracking

### Data Models

- **CognitiveState**: Daily cognitive capacity snapshot
- **Task**: Micro-task with clear boundaries (5-10 min)
- **Project**: Collection of related tasks
- **EnergyCost**: low/medium/high cognitive load
- **BurnoutLevel**: low/medium/high/critical fatigue
- **TaskStatus**: pending/in_progress/completed/blocked/paused

## 💾 Data Storage

By default, data is stored in `~/.neuro_executive/`:

```
~/.neuro_executive/
├── cognitive_state.json  # Daily check-in history
├── projects.json         # Project definitions
└── tasks.json           # Task database
```

Custom storage location:

```python
from pathlib import Path

coordinator = NeuroExecutiveCoordinator(
    storage_path=Path("/custom/path")
)
```

## 🎨 Example Use Cases

### Morning Routine

```python
# Check in when you start your day
coordinator.record_checkin({
    "burnout_level": "medium",
    "medication_taken": True,
    "energy_level": 6,
})

# Get recommendations for first work block
recommended = coordinator.get_recommended_tasks(time_available=25)

# Start with the top recommendation
print(f"Start with: {recommended[0].title}")
print(f"You'll be done when: {recommended[0].success_criteria}")
```

### When Overwhelmed

```python
# Let Claude decide what to work on
suggested = await coordinator.suggest_next_task()

# It will pick something that:
# - Matches your current energy
# - Builds momentum
# - Has dependencies met
# - Fits your current capacity
```

### Project Planning

```python
# Turn ideas into actionable steps
project, tasks = await coordinator.create_project_from_description("""
    I want to learn basic machine learning.
    Complete a simple project with Python and scikit-learn.
    Should understand the fundamentals by the end.
""")

# Get realistic timeline
summary = coordinator.get_project_summary(project.id)
print(f"At your current capacity: {summary['estimated_timeline']['estimated_days']} days")
```

## 🔧 Configuration

### Claude API Options

```python
from claude_agent_sdk import ClaudeAgentOptions

options = ClaudeAgentOptions(
    model="claude-sonnet-4-5",
    max_tokens=4096,
)

coordinator = NeuroExecutiveCoordinator(claude_options=options)
```

### Adjusting Task Parameters

```python
# When decomposing projects
project, tasks = await coordinator.task_decomposer.decompose_project(
    description="...",
    max_task_duration=5,  # Extra short tasks (5 min max)
    cognitive_state=coordinator.get_current_cognitive_state()
)
```

## 🧪 Testing

Run tests:

```bash
python -m pytest tests/test_neuro_executive.py -v
```

## 🤝 Contributing

This is part of the Claude Agent SDK. Contributions welcome!

## 📄 License

Same as Claude Agent SDK

## 💡 Tips for Success

1. **Daily Check-Ins**: Do them consistently for best results
2. **Be Honest**: The system adapts to YOUR capacity, not ideal capacity
3. **Take Breaks**: Follow the break recommendations
4. **Small Wins**: Trust the low-energy task suggestions when tired
5. **Iterate**: Refine tasks if they don't feel right
6. **Track Trends**: Review weekly burnout patterns

## 🆘 Troubleshooting

### "Tasks are too long/short"

Adjust max duration when creating projects:

```python
project, tasks = await coordinator.task_decomposer.decompose_project(
    description,
    max_task_duration=5  # or 15, depending on need
)
```

### "Apple Notes not working"

Apple Notes integration only works on macOS. Ensure:
- Notes.app is installed
- Python has accessibility permissions
- AppleScript is allowed

### "Recommendations don't match my capacity"

Make sure you've done today's check-in:

```python
if coordinator.needs_daily_checkin():
    coordinator.record_checkin({...})
```

## 📖 Further Reading

- [ADHD Task Management Strategies](https://example.com)
- [Executive Function Support](https://example.com)
- [Claude Agent SDK Documentation](https://docs.anthropic.com/claude-agent-sdk)

---

Built with ❤️ to support neurodivergent productivity
