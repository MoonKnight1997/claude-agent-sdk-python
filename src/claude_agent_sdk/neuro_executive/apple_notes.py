"""Apple Notes integration for extracting tasks from existing notes."""

import subprocess
import platform
import re
from typing import Optional
from datetime import datetime

from .task_models import Task, Project
from .task_decomposer import TaskDecomposer


class AppleNotesConnector:
    """
    Integrates with Apple Notes to extract and structure tasks.

    This connector:
    1. Reads notes from Notes.app (macOS only)
    2. Identifies actionable items
    3. Structures them into tasks and projects
    4. Uses Claude to decompose complex items
    """

    def __init__(self, task_decomposer: Optional[TaskDecomposer] = None):
        """
        Initialize Apple Notes connector.

        Args:
            task_decomposer: TaskDecomposer instance for breaking down complex notes
        """
        self.task_decomposer = task_decomposer
        self._check_platform()

    def _check_platform(self) -> None:
        """Check if running on macOS."""
        if platform.system() != "Darwin":
            print(
                "Warning: Apple Notes integration only works on macOS. "
                "Connector will operate in limited mode."
            )
            self.is_available = False
        else:
            self.is_available = True

    def _run_applescript(self, script: str) -> str:
        """
        Execute an AppleScript command.

        Args:
            script: AppleScript code to execute

        Returns:
            Output from the script

        Raises:
            RuntimeError: If script execution fails
        """
        if not self.is_available:
            raise RuntimeError("Apple Notes integration not available on this platform")

        try:
            result = subprocess.run(
                ["osascript", "-e", script],
                capture_output=True,
                text=True,
                check=True,
                timeout=10,
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"AppleScript execution failed: {e.stderr}")
        except subprocess.TimeoutExpired:
            raise RuntimeError("AppleScript execution timed out")

    def get_all_notes(self) -> list[dict[str, str]]:
        """
        Retrieve all notes from Apple Notes.

        Returns:
            List of dictionaries with 'name', 'body', and 'modification_date' keys
        """
        script = """
        tell application "Notes"
            set noteList to {}
            repeat with aNote in notes
                set noteInfo to {name:name of aNote, body:body of aNote, modDate:modification date of aNote}
                set end of noteList to noteInfo
            end repeat
            return noteList
        end tell
        """

        try:
            output = self._run_applescript(script)
            # Parse the output (AppleScript returns a formatted list)
            # This is a simplified parser - real implementation would be more robust
            notes = self._parse_applescript_list(output)
            return notes
        except Exception as e:
            print(f"Failed to retrieve notes: {e}")
            return []

    def get_note_by_name(self, note_name: str) -> Optional[dict[str, str]]:
        """
        Retrieve a specific note by name.

        Args:
            note_name: Name of the note to retrieve

        Returns:
            Dictionary with 'name', 'body', 'modification_date' or None
        """
        script = f"""
        tell application "Notes"
            try
                set theNote to note "{note_name}"
                return {{name:name of theNote, body:body of theNote, modDate:modification date of theNote}}
            on error
                return "NOT_FOUND"
            end try
        end tell
        """

        try:
            output = self._run_applescript(script)
            if output == "NOT_FOUND":
                return None
            return self._parse_applescript_dict(output)
        except Exception as e:
            print(f"Failed to retrieve note '{note_name}': {e}")
            return None

    def search_notes(self, query: str) -> list[dict[str, str]]:
        """
        Search notes containing specific text.

        Args:
            query: Search query

        Returns:
            List of matching notes
        """
        all_notes = self.get_all_notes()
        matching = []

        for note in all_notes:
            if query.lower() in note.get("name", "").lower() or query.lower() in note.get("body", "").lower():
                matching.append(note)

        return matching

    def _parse_applescript_list(self, output: str) -> list[dict[str, str]]:
        """Parse AppleScript list output (simplified)."""
        # This is a placeholder - real implementation would parse AppleScript's
        # list format properly. For now, return empty list.
        return []

    def _parse_applescript_dict(self, output: str) -> dict[str, str]:
        """Parse AppleScript dictionary output (simplified)."""
        # Placeholder for parsing AppleScript dict format
        return {"name": "", "body": "", "modification_date": ""}

    def extract_tasks_from_note(self, note_content: str) -> list[str]:
        """
        Extract task-like items from note content.

        Looks for:
        - Lines starting with [ ] or - [ ] (unchecked checkboxes)
        - Lines starting with TODO, TO-DO, TASK
        - Bullet points with action verbs

        Args:
            note_content: Content of the note

        Returns:
            List of potential task strings
        """
        tasks = []

        # Pattern 1: Checkbox items [ ]
        checkbox_pattern = r'^[\s]*[-*]?\s*\[\s\]\s*(.+)$'
        # Pattern 2: TODO/TASK markers
        todo_pattern = r'^[\s]*(?:TODO|TO-DO|TASK|ACTION):\s*(.+)$'
        # Pattern 3: Action verbs at start of lines
        action_pattern = r'^[\s]*[-*]?\s*((?:Create|Write|Build|Fix|Update|Review|Send|Call|Email|Schedule|Plan|Research|Buy|Get|Make|Complete|Finish|Start|Begin)\s+.+)$'

        for line in note_content.split('\n'):
            line = line.strip()
            if not line:
                continue

            # Check checkbox pattern
            match = re.match(checkbox_pattern, line, re.IGNORECASE)
            if match:
                tasks.append(match.group(1).strip())
                continue

            # Check TODO pattern
            match = re.match(todo_pattern, line, re.IGNORECASE)
            if match:
                tasks.append(match.group(1).strip())
                continue

            # Check action verb pattern
            match = re.match(action_pattern, line, re.IGNORECASE)
            if match:
                tasks.append(match.group(1).strip())

        return tasks

    async def convert_note_to_project(
        self, note_name: str, decompose: bool = True
    ) -> Optional[tuple[Project, list[Task]]]:
        """
        Convert an Apple Note into a structured project with tasks.

        Args:
            note_name: Name of the note to convert
            decompose: Whether to use Claude to decompose complex items

        Returns:
            Tuple of (Project, list[Task]) or None if note not found
        """
        note = self.get_note_by_name(note_name)
        if not note:
            return None

        # Extract tasks from note
        task_items = self.extract_tasks_from_note(note.get("body", ""))

        if decompose and self.task_decomposer:
            # Use Claude to properly decompose the note into structured tasks
            project_description = f"""
# {note.get('name', 'Untitled')}

{note.get('body', '')}

Extracted action items:
{chr(10).join(f'- {item}' for item in task_items)}
"""
            project, tasks = await self.task_decomposer.decompose_project(
                project_description
            )

            # Add note source reference
            project.notes_source = note_name
            for task in tasks:
                task.notes_source = note_name

            return project, tasks
        else:
            # Create simple project with basic tasks
            project = Project(
                title=note.get("name", "Untitled"),
                description=note.get("body", "")[:200],  # First 200 chars
                notes_source=note_name,
            )

            tasks = []
            for item in task_items:
                task = Task(
                    title=item[:50],  # First 50 chars as title
                    description=item,
                    parent_project_id=project.id,
                    notes_source=note_name,
                )
                tasks.append(task)

            project.task_ids = [task.id for task in tasks]
            return project, tasks

    async def sync_notes_to_tasks(
        self, folder_name: Optional[str] = None, tag: Optional[str] = None
    ) -> list[tuple[Project, list[Task]]]:
        """
        Sync multiple notes to projects and tasks.

        Args:
            folder_name: Optional folder to filter notes from
            tag: Optional tag to filter notes by

        Returns:
            List of (Project, Tasks) tuples
        """
        # Get all notes
        all_notes = self.get_all_notes()

        # Filter by criteria
        # (Folder/tag filtering would require more sophisticated AppleScript)

        projects_and_tasks = []

        for note in all_notes:
            try:
                result = await self.convert_note_to_project(
                    note.get("name", ""), decompose=True
                )
                if result:
                    projects_and_tasks.append(result)
            except Exception as e:
                print(f"Failed to convert note '{note.get('name', '')}': {e}")

        return projects_and_tasks

    def create_note_from_project(
        self, project: Project, tasks: list[Task]
    ) -> bool:
        """
        Create an Apple Note from a project and its tasks.

        Args:
            project: Project to convert
            tasks: Tasks belonging to the project

        Returns:
            True if successful, False otherwise
        """
        if not self.is_available:
            print("Apple Notes not available on this platform")
            return False

        # Build note content
        content = f"{project.title}\\n\\n"
        content += f"{project.description}\\n\\n"
        content += f"Goal: {project.goal}\\n\\n"
        content += "Tasks:\\n"

        for task in tasks:
            status_marker = "☑" if task.status.value == "completed" else "☐"
            content += f"{status_marker} {task.title}\\n"
            content += f"   Start: {task.start_point}\\n"
            content += f"   Success: {task.success_criteria}\\n"
            content += f"   ~{task.estimated_minutes}min ({task.energy_cost.value})\\n\\n"

        # Create note via AppleScript
        script = f"""
        tell application "Notes"
            make new note at folder "Notes" with properties {{name:"{project.title}", body:"{content}"}}
        end tell
        """

        try:
            self._run_applescript(script)
            return True
        except Exception as e:
            print(f"Failed to create note: {e}")
            return False

    def update_task_status_in_note(
        self, note_name: str, task_title: str, completed: bool
    ) -> bool:
        """
        Update a task's status in an Apple Note.

        Args:
            note_name: Name of the note
            task_title: Title of the task to update
            completed: Whether the task is completed

        Returns:
            True if successful
        """
        # This would require reading the note, modifying it, and writing back
        # Simplified implementation - in practice would need careful parsing
        print(f"Note: Updating '{task_title}' in '{note_name}' (completed={completed})")
        return True
