"""Task decomposition engine using Claude to break down complex projects."""

import json
from typing import Optional
from claude_agent_sdk import query, ClaudeAgentOptions
from .task_models import Task, Project, EnergyCost
from .cognitive_state import CognitiveState


class TaskDecomposer:
    """
    Uses Claude to intelligently decompose complex projects into micro-tasks.

    This engine considers:
    - ADHD/ASD-friendly task sizing (5-10 minutes)
    - Clear start points and success criteria
    - Cognitive load and energy costs
    - Logical dependencies between tasks
    """

    def __init__(self, options: Optional[ClaudeAgentOptions] = None):
        """
        Initialize task decomposer.

        Args:
            options: Claude agent options for API configuration
        """
        self.options = options or ClaudeAgentOptions()

    async def decompose_project(
        self,
        project_description: str,
        cognitive_state: Optional[CognitiveState] = None,
        max_task_duration: int = 10,
    ) -> tuple[Project, list[Task]]:
        """
        Decompose a project description into a structured project and micro-tasks.

        Args:
            project_description: Natural language description of the project
            cognitive_state: Current cognitive state for capacity-aware decomposition
            max_task_duration: Maximum task duration in minutes

        Returns:
            Tuple of (Project, list of Tasks)
        """
        # Build the decomposition prompt
        prompt = self._build_decomposition_prompt(
            project_description, cognitive_state, max_task_duration
        )

        # Query Claude for decomposition
        response_text = ""
        async for message in query(prompt=prompt, options=self.options):
            if hasattr(message, "content"):
                if isinstance(message.content, str):
                    response_text += message.content
                elif isinstance(message.content, list):
                    for block in message.content:
                        if hasattr(block, "text"):
                            response_text += block.text

        # Parse the response
        project, tasks = self._parse_decomposition_response(response_text)
        return project, tasks

    def _build_decomposition_prompt(
        self,
        project_description: str,
        cognitive_state: Optional[CognitiveState],
        max_task_duration: int,
    ) -> str:
        """Build the prompt for project decomposition."""
        cognitive_context = ""
        if cognitive_state:
            capacity = cognitive_state.get_task_capacity()
            cognitive_context = f"""

## Current Cognitive Context
- Burnout Level: {cognitive_state.burnout_level.value}
- Energy Level: {cognitive_state.energy_level}/10
- Max Focus Duration: {cognitive_state.max_focus_minutes} minutes
- Recommended Task Capacity:
  - Low Energy Tasks: {capacity[EnergyCost.LOW]}
  - Medium Energy Tasks: {capacity[EnergyCost.MEDIUM]}
  - High Energy Tasks: {capacity[EnergyCost.HIGH]}
"""

        prompt = f"""You are an expert executive function coach specializing in ADHD/ASD support.

Your task is to decompose the following project into micro-tasks that are optimized for individuals with executive dysfunction.

## Project Description
{project_description}
{cognitive_context}

## Decomposition Guidelines

1. **Micro-Task Sizing**: Each task should take {max_task_duration} minutes or less
2. **Clear Start Points**: Every task must have an unambiguous starting action
3. **Success Criteria**: Define what "done" looks like for each task
4. **Energy Assessment**: Categorize tasks as low/medium/high energy cost
5. **Dependencies**: Identify which tasks must be completed before others
6. **Context Preservation**: Include enough context so tasks make sense in isolation

## Energy Cost Definitions
- **Low**: Minimal cognitive load (e.g., filing, simple data entry, organizing)
- **Medium**: Moderate focus required (e.g., writing emails, basic coding, research)
- **High**: Deep focus and sustained attention (e.g., complex problem-solving, creative work)

## Output Format

Provide your response as a JSON object with this structure:

```json
{{
  "project": {{
    "title": "Clear, concise project title",
    "description": "Brief project description",
    "goal": "What success looks like for the entire project",
    "tags": ["tag1", "tag2"]
  }},
  "tasks": [
    {{
      "title": "Task title",
      "description": "What needs to be done",
      "start_point": "Exact action to begin (e.g., 'Open file X', 'Navigate to Y')",
      "success_criteria": "How you know this task is complete",
      "estimated_minutes": 5-10,
      "energy_cost": "low|medium|high",
      "dependencies": ["task_index_numbers that must be completed first"],
      "context": "Any additional context needed"
    }}
  ]
}}
```

## Important Notes
- Number tasks in logical order
- Use dependency indices (0-based) to reference earlier tasks
- Aim for 5-15 tasks depending on project complexity
- Prioritize clear, actionable language
- Avoid vague terms like "review" or "check" without specifics

Please decompose the project now."""

        return prompt

    def _parse_decomposition_response(
        self, response_text: str
    ) -> tuple[Project, list[Task]]:
        """Parse Claude's decomposition response into Project and Tasks."""
        # Extract JSON from response (handle markdown code blocks)
        json_text = response_text
        if "```json" in response_text:
            json_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            json_text = response_text.split("```")[1].split("```")[0].strip()

        try:
            data = json.loads(json_text)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse decomposition response: {e}")

        # Create Project
        project_data = data.get("project", {})
        project = Project(
            title=project_data.get("title", "Untitled Project"),
            description=project_data.get("description", ""),
            goal=project_data.get("goal", ""),
            tags=project_data.get("tags", []),
        )

        # Create Tasks
        tasks = []
        task_data_list = data.get("tasks", [])

        for i, task_data in enumerate(task_data_list):
            # Parse energy cost
            energy_str = task_data.get("energy_cost", "medium").lower()
            if energy_str == "low":
                energy_cost = EnergyCost.LOW
            elif energy_str == "high":
                energy_cost = EnergyCost.HIGH
            else:
                energy_cost = EnergyCost.MEDIUM

            # Parse dependencies (convert task indices to IDs after all tasks created)
            dependency_indices = task_data.get("dependencies", [])

            task = Task(
                title=task_data.get("title", f"Task {i+1}"),
                description=task_data.get("description", ""),
                start_point=task_data.get("start_point", ""),
                success_criteria=task_data.get("success_criteria", ""),
                estimated_minutes=task_data.get("estimated_minutes", 10),
                energy_cost=energy_cost,
                context=task_data.get("context", ""),
                parent_project_id=project.id,
            )
            tasks.append(task)

        # Resolve dependencies by converting indices to task IDs
        for i, task_data in enumerate(task_data_list):
            dependency_indices = task_data.get("dependencies", [])
            if dependency_indices:
                tasks[i].dependencies = [
                    tasks[dep_idx].id
                    for dep_idx in dependency_indices
                    if 0 <= dep_idx < len(tasks)
                ]

        # Link tasks to project
        project.task_ids = [task.id for task in tasks]

        return project, tasks

    async def refine_task(
        self, task: Task, refinement_request: str
    ) -> Task:
        """
        Refine a specific task based on user feedback or needs.

        Args:
            task: The task to refine
            refinement_request: What aspect needs refinement

        Returns:
            Refined task
        """
        prompt = f"""You are an executive function coach helping refine a task.

## Current Task
- Title: {task.title}
- Description: {task.description}
- Start Point: {task.start_point}
- Success Criteria: {task.success_criteria}
- Estimated Minutes: {task.estimated_minutes}
- Energy Cost: {task.energy_cost.value}

## Refinement Request
{refinement_request}

Please provide a refined version of this task. Keep it to {task.estimated_minutes} minutes or less, with clear start points and success criteria.

Output as JSON:
```json
{{
  "title": "...",
  "description": "...",
  "start_point": "...",
  "success_criteria": "...",
  "estimated_minutes": 5-10,
  "energy_cost": "low|medium|high",
  "context": "..."
}}
```"""

        response_text = ""
        async for message in query(prompt=prompt, options=self.options):
            if hasattr(message, "content"):
                if isinstance(message.content, str):
                    response_text += message.content
                elif isinstance(message.content, list):
                    for block in message.content:
                        if hasattr(block, "text"):
                            response_text += block.text

        # Parse refined task
        json_text = response_text
        if "```json" in response_text:
            json_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            json_text = response_text.split("```")[1].split("```")[0].strip()

        try:
            data = json.loads(json_text)
        except json.JSONDecodeError:
            # If parsing fails, return original task
            return task

        # Update task with refined data
        task.title = data.get("title", task.title)
        task.description = data.get("description", task.description)
        task.start_point = data.get("start_point", task.start_point)
        task.success_criteria = data.get("success_criteria", task.success_criteria)
        task.estimated_minutes = data.get("estimated_minutes", task.estimated_minutes)

        energy_str = data.get("energy_cost", task.energy_cost.value).lower()
        if energy_str == "low":
            task.energy_cost = EnergyCost.LOW
        elif energy_str == "high":
            task.energy_cost = EnergyCost.HIGH
        else:
            task.energy_cost = EnergyCost.MEDIUM

        task.context = data.get("context", task.context)

        return task

    async def suggest_next_task(
        self,
        available_tasks: list[Task],
        cognitive_state: CognitiveState,
        completed_tasks: list[Task],
    ) -> Optional[Task]:
        """
        Use Claude to suggest the best next task based on current state.

        Args:
            available_tasks: Tasks that are ready to be worked on
            cognitive_state: Current cognitive capacity
            completed_tasks: Recently completed tasks for context

        Returns:
            Suggested task or None
        """
        if not available_tasks:
            return None

        # Build context about available tasks
        task_summaries = []
        for i, task in enumerate(available_tasks):
            task_summaries.append(
                f"{i}. [{task.energy_cost.value}] {task.title} (~{task.estimated_minutes}min)"
            )

        capacity = cognitive_state.get_task_capacity()

        prompt = f"""You are an executive function coach helping select the optimal next task.

## Current Cognitive State
- Burnout Level: {cognitive_state.burnout_level.value}
- Energy Level: {cognitive_state.energy_level}/10
- Recommended Capacity Today:
  - Low energy tasks: {capacity[EnergyCost.LOW]}
  - Medium energy tasks: {capacity[EnergyCost.MEDIUM]}
  - High energy tasks: {capacity[EnergyCost.HIGH]}

## Available Tasks
{chr(10).join(task_summaries)}

## Recently Completed
{', '.join([t.title for t in completed_tasks[-3:]]) if completed_tasks else 'None'}

Based on the current cognitive state and available tasks, which task index (0-{len(available_tasks)-1}) would you recommend starting next?

Consider:
1. Energy level vs task energy cost
2. Building momentum with small wins
3. Task dependencies and logical flow
4. Avoiding cognitive overload

Respond with just the task index number (e.g., "0" or "2")."""

        response_text = ""
        async for message in query(prompt=prompt, options=self.options):
            if hasattr(message, "content"):
                if isinstance(message.content, str):
                    response_text += message.content
                elif isinstance(message.content, list):
                    for block in message.content:
                        if hasattr(block, "text"):
                            response_text += block.text

        # Parse the index
        try:
            index = int(response_text.strip().split()[0])
            if 0 <= index < len(available_tasks):
                return available_tasks[index]
        except (ValueError, IndexError):
            pass

        # Fallback to first available task
        return available_tasks[0] if available_tasks else None
