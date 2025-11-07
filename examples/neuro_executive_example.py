"""
Example: Using the NeuroExecutive Coordinator

This example demonstrates how to use the NeuroExecutive Coordinator
as an external executive function system for ADHD/ASD support.
"""

import asyncio
from claude_agent_sdk.neuro_executive import (
    NeuroExecutiveCoordinator,
    BurnoutLevel,
)


async def main():
    """Main example flow."""
    print("=" * 60)
    print("NeuroExecutive Coordinator - Example Usage")
    print("=" * 60)
    print()

    # Initialize the coordinator
    print("📋 Initializing NeuroExecutive Coordinator...")
    coordinator = NeuroExecutiveCoordinator()
    print("✓ Coordinator initialized")
    print()

    # === Step 1: Daily Cognitive Check-In ===
    print("=" * 60)
    print("STEP 1: Daily Cognitive Check-In")
    print("=" * 60)
    print()

    if coordinator.needs_daily_checkin():
        print("⏰ Daily check-in needed!")
        print()
        print(coordinator.get_checkin_prompt())
        print()

        # Simulate user check-in response
        checkin_data = {
            "burnout_level": "medium",
            "medication_taken": True,
            "hours_slept": 7.5,
            "energy_level": 6,
            "stress_level": 5,
            "sensory_overwhelm": False,
            "notes": "Feeling okay today, ready to work",
        }

        print("📝 Recording check-in...")
        cognitive_state = coordinator.record_checkin(checkin_data)
        print(f"✓ Check-in recorded")
        print(f"  - Burnout Level: {cognitive_state.burnout_level.value}")
        print(f"  - Energy: {cognitive_state.energy_level}/10")
        print(f"  - Medication: {'Yes' if cognitive_state.medication_taken else 'No'}")
        print()

        # Show capacity
        capacity = cognitive_state.get_task_capacity()
        print("📊 Today's Recommended Task Capacity:")
        print(f"  - Low Energy Tasks: {capacity['low']}")
        print(f"  - Medium Energy Tasks: {capacity['medium']}")
        print(f"  - High Energy Tasks: {capacity['high']}")
        print(f"  - Max Focus Duration: {cognitive_state.get_recommended_max_task_duration()} min")
    else:
        print("✓ Already checked in today")
        cognitive_state = coordinator.get_current_cognitive_state()

    print()

    # === Step 2: Create a Project ===
    print("=" * 60)
    print("STEP 2: Create Project from Description")
    print("=" * 60)
    print()

    project_description = """
    Build a personal dashboard web app to track my daily habits.

    The app should:
    - Show today's tasks and completed items
    - Display habit streaks (exercise, meditation, reading)
    - Have a simple, calming interface
    - Store data locally (no backend needed for now)

    I want to use React and possibly localStorage for persistence.
    This is for my own use, not production.
    """

    print("🎯 Project Description:")
    print(project_description)
    print()
    print("🤖 Using Claude to decompose into micro-tasks...")
    print("   (This may take a moment...)")
    print()

    try:
        project, tasks = await coordinator.create_project_from_description(
            project_description
        )

        print(f"✓ Project created: {project.title}")
        print(f"  - Goal: {project.goal}")
        print(f"  - Total tasks: {len(tasks)}")
        print()

        print("📝 Generated Tasks:")
        for i, task in enumerate(tasks[:5], 1):  # Show first 5 tasks
            print(f"\n{i}. {task.title}")
            print(f"   ⏱  Duration: ~{task.estimated_minutes} minutes")
            print(f"   ⚡ Energy: {task.energy_cost.value}")
            print(f"   🚀 Start: {task.start_point}")
            print(f"   ✅ Success: {task.success_criteria}")

        if len(tasks) > 5:
            print(f"\n   ... and {len(tasks) - 5} more tasks")

        print()

        # === Step 3: Get Recommendations ===
        print("=" * 60)
        print("STEP 3: Get Task Recommendations")
        print("=" * 60)
        print()

        coordinator.start_work_session()
        print("🚀 Starting work session...")
        print()

        # Get recommended tasks for 30-minute session
        recommended = coordinator.get_recommended_tasks(time_available=30)

        print(f"💡 Recommended tasks for next 30 minutes:")
        print(f"   (Based on your energy level and capacity)")
        print()

        for i, task in enumerate(recommended[:3], 1):
            print(f"{i}. [{task.energy_cost.value}] {task.title}")
            print(f"   (~{task.estimated_minutes} min)")

        print()

        # === Step 4: Get AI Suggestion ===
        print("=" * 60)
        print("STEP 4: AI-Powered Next Task Suggestion")
        print("=" * 60)
        print()

        print("🤖 Asking Claude which task to do first...")
        suggested_task = await coordinator.suggest_next_task()

        if suggested_task:
            print(f"\n✨ Suggested Next Task: {suggested_task.title}")
            print(f"   Why: This {suggested_task.energy_cost.value}-energy task")
            print(f"        matches your current capacity and builds momentum")
            print()
            print(f"   🚀 Start here: {suggested_task.start_point}")
            print(f"   ✅ You're done when: {suggested_task.success_criteria}")

        print()

        # === Step 5: Simulate Task Completion ===
        print("=" * 60)
        print("STEP 5: Complete Tasks & Check Progress")
        print("=" * 60)
        print()

        # Simulate completing first task
        if recommended:
            first_task = recommended[0]
            print(f"✓ Marking '{first_task.title}' as complete...")
            coordinator.mark_task_complete(first_task.id)
            coordinator.current_session_minutes += first_task.estimated_minutes
            print(f"✓ Task completed!")
            print()

            # Check break recommendation
            break_rec = coordinator.check_break_recommendation()
            if break_rec["should_break"]:
                print(f"🛑 Break Recommendation: {break_rec['reason']}")
                print(f"   Duration: {break_rec['duration_minutes']} minutes")
                print(f"   Activity: {break_rec['activity']}")
            else:
                print(f"💪 {break_rec['reason']}")

        print()

        # === Step 6: Project Summary ===
        print("=" * 60)
        print("STEP 6: Project Progress Summary")
        print("=" * 60)
        print()

        summary = coordinator.get_project_summary(project.id)
        if summary:
            print(f"📊 Project: {summary['project']['title']}")
            print(f"   Progress: {summary['completion_percentage']:.1f}%")
            print(f"   Completed: {summary['completed_tasks']}/{summary['total_tasks']} tasks")
            print()

            if summary['estimated_timeline']:
                timeline = summary['estimated_timeline']
                print(f"   ⏰ Estimated Time Remaining:")
                print(f"      - {timeline['estimated_days']} days at current capacity")
                print(f"      - ~{timeline['total_hours']} total hours")
                print()
                print(f"   💡 {timeline['note']}")

        print()

        # === Step 7: Daily Summary ===
        print("=" * 60)
        print("STEP 7: Daily Progress Summary")
        print("=" * 60)
        print()

        daily = coordinator.get_daily_summary()
        print(f"📅 Date: {daily['date']}")
        print(f"   Tasks completed today: {daily['tasks_completed']}")
        print(f"   Tasks still pending: {daily['total_pending_tasks']}")
        print()

        if daily['completed_task_details']:
            print("   ✓ Completed tasks:")
            for task_detail in daily['completed_task_details']:
                print(f"     - {task_detail['title']}")
                print(f"       ({task_detail['energy_cost']}, ~{task_detail['actual_minutes']}min)")

        print()

        # End session
        session_summary = coordinator.end_work_session()
        print(f"🏁 Work session ended")
        print(f"   Duration: {session_summary['duration_minutes']} minutes")
        print(f"   Tasks completed: {session_summary['tasks_completed']}")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

    print()
    print("=" * 60)
    print("Example Complete!")
    print("=" * 60)
    print()
    print("💡 Tips:")
    print("  - Run daily check-ins to adjust task recommendations")
    print("  - Use Apple Notes integration to import existing task lists")
    print("  - Let the AI suggest tasks when feeling overwhelmed")
    print("  - Take breaks when recommended!")
    print()


if __name__ == "__main__":
    asyncio.run(main())
