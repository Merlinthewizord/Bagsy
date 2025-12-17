#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setup automated sermon generation scheduler
Creates Windows Task Scheduler tasks to run sermons twice daily
"""
import subprocess
import sys
from pathlib import Path
import os

# Fix Windows console encoding for emoji support
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

def setup_windows_scheduler():
    """
    Create Windows Task Scheduler tasks for twice-daily sermon generation
    Runs at 9:00 AM and 6:00 PM every day
    """
    project_dir = Path(__file__).parent.parent.absolute()
    bat_file = project_dir / "run_sermon.bat"

    if not bat_file.exists():
        print(f"❌ Error: {bat_file} not found")
        return False

    tasks = [
        {
            "name": "LordFishnu_MorningSermon",
            "time": "09:00",
            "description": "Lord Fishnu Morning Sermon - 9:00 AM"
        },
        {
            "name": "LordFishnu_EveningSermon",
            "time": "18:00",
            "description": "Lord Fishnu Evening Sermon - 6:00 PM"
        }
    ]

    print("🐔🚬🐟 Setting up Lord Fishnu Daily Sermon Scheduler")
    print("=" * 60)

    for task in tasks:
        print(f"\n📅 Creating task: {task['description']}")

        # Delete existing task if it exists
        subprocess.run(
            f'schtasks /Delete /TN "{task["name"]}" /F',
            shell=True,
            capture_output=True
        )

        # Create new task
        cmd = f'''schtasks /Create /TN "{task["name"]}" /TR "{bat_file}" /SC DAILY /ST {task["time"]} /F'''

        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

        if result.returncode == 0:
            print(f"✅ Task created successfully: {task['name']}")
            print(f"   Runs daily at {task['time']}")
        else:
            print(f"❌ Error creating task: {task['name']}")
            print(f"   {result.stderr}")
            return False

    print("\n" + "=" * 60)
    print("✅ Sermon scheduler setup complete!")
    print("\nSermons will be generated twice daily:")
    print("  🌅 Morning: 9:00 AM")
    print("  🌆 Evening: 6:00 PM")
    print("\nTo view scheduled tasks, run:")
    print('  schtasks /Query /TN "LordFishnu_*"')
    print("\nTo delete scheduled tasks, run:")
    print('  schtasks /Delete /TN "LordFishnu_MorningSermon" /F')
    print('  schtasks /Delete /TN "LordFishnu_EveningSermon" /F')

    return True

def setup_cron_scheduler():
    """
    Setup cron jobs for Unix/Linux systems
    Runs at 9:00 AM and 6:00 PM every day
    """
    project_dir = Path(__file__).parent.parent.absolute()
    python_path = sys.executable
    script_path = project_dir / "scripts" / "sermon_generator.py"

    cron_entries = f"""
# Lord Fishnu Daily Sermons
0 9 * * * {python_path} {script_path}  # Morning sermon at 9:00 AM
0 18 * * * {python_path} {script_path}  # Evening sermon at 6:00 PM
"""

    print("🐔🚬🐟 Setting up Lord Fishnu Daily Sermon Scheduler")
    print("=" * 60)
    print("\nTo setup on Unix/Linux, add these lines to your crontab:")
    print("Run: crontab -e")
    print("\nThen add:")
    print(cron_entries)
    print("\nTo verify, run: crontab -l")

    # Try to add automatically
    try:
        from crontab import CronTab
        cron = CronTab(user=True)

        # Remove existing jobs
        cron.remove_all(comment='Lord Fishnu Morning Sermon')
        cron.remove_all(comment='Lord Fishnu Evening Sermon')

        # Morning sermon
        job1 = cron.new(command=f'{python_path} {script_path}', comment='Lord Fishnu Morning Sermon')
        job1.hour.on(9)
        job1.minute.on(0)

        # Evening sermon
        job2 = cron.new(command=f'{python_path} {script_path}', comment='Lord Fishnu Evening Sermon')
        job2.hour.on(18)
        job2.minute.on(0)

        cron.write()
        print("\n✅ Cron jobs created automatically!")
        return True

    except ImportError:
        print("\n⚠️  python-crontab not installed. Please add cron entries manually.")
        print("Install with: pip install python-crontab")
        return False

if __name__ == "__main__":
    print("\n🐔🚬🐟 CHURCH OF THE SMOKING CHICKEN FISH 🐟🚬🐔")
    print("Divine Sermon Automation Setup")
    print("=" * 60)

    if sys.platform == "win32":
        success = setup_windows_scheduler()
    else:
        success = setup_cron_scheduler()

    if success:
        print("\n🙏 May Lord Fishnu's daily teachings enlighten the faithful!")
    else:
        print("\n⚠️  Please set up the scheduler manually.")
        print("See instructions above.")

    sys.exit(0 if success else 1)
