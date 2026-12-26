
import json
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import streamlit as st
import config
import backup_manager


BACKUP_DIR = config.BASE_DIR / "backups"
SETTINGS_FILE = BACKUP_DIR / "backup_schedule.json"
STATE_FILE = BACKUP_DIR / "backup_scheduler_state.json"

BACKUP_DIR.mkdir(parents=True, exist_ok=True)


def default_settings():
    return {
        "enabled": False,
        "frequency": "Daily",
        "time": "09:00",
        "weekday": "Monday",
        "keep_backups": 10
    }


def load_settings():
    if not SETTINGS_FILE.exists():
        return default_settings()

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        settings = default_settings()
        settings.update(data)
        return settings
    except (OSError, json.JSONDecodeError):
        return default_settings()


def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)


def load_state():
    if not STATE_FILE.exists():
        return {"last_run": None, "last_backup": None}

    try:
        with open(STATE_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return {"last_run": None, "last_backup": None}


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as file:
        json.dump(state, file, indent=4)


def cleanup_old_backups(keep_count):
    backups = backup_manager.get_backup_files()
    deleted = []

    for old_backup in backups[max(1, keep_count):]:
        backup_manager.delete_backup(old_backup.name)
        deleted.append(old_backup.name)

    return deleted


def run_scheduled_backup():
    backup_path = backup_manager.create_project_backup()

    state = load_state()
    now = datetime.now()

    state["last_run"] = now.isoformat(timespec="seconds")
    state["last_backup"] = str(backup_path.name)
    save_state(state)

    settings = load_settings()
    cleanup_old_backups(settings["keep_backups"])

    return backup_path


def is_backup_due(settings, state, now=None):
    if not settings.get("enabled", False):
        return False

    now = now or datetime.now()

    try:
        scheduled_time = datetime.strptime(
            settings["time"], "%H:%M"
        ).time()
    except (ValueError, KeyError):
        return False

    if now.time() < scheduled_time:
        return False

    last_run = state.get("last_run")

    if last_run:
        try:
            last_run_date = datetime.fromisoformat(last_run).date()
        except ValueError:
            last_run_date = None

        if last_run_date == now.date():
            return False

    if settings.get("frequency") == "Weekly":
        weekdays = {
            "Monday": 0,
            "Tuesday": 1,
            "Wednesday": 2,
            "Thursday": 3,
            "Friday": 4,
            "Saturday": 5,
            "Sunday": 6
        }

        if now.weekday() != weekdays.get(settings.get("weekday")):
            return False

    return True


def run_scheduler():
    print("Fitness App Backup Scheduler started!")
    print("Keep this terminal running for automatic backups.")
    print("Press CTRL + C to stop.")

    while True:
        try:
            settings = load_settings()
            state = load_state()
            now = datetime.now()

            if is_backup_due(settings, state, now):
                print("Scheduled backup started:", now)

                backup_path = run_scheduled_backup()

                print("Backup created:", backup_path)

            time.sleep(30)

        except KeyboardInterrupt:
            print("Backup Scheduler stopped.")
            break

        except Exception as error:
            print("Scheduler error:", error)
            time.sleep(30)


def show_backup_scheduler():
    st.title("Automated Backup Scheduler")
    st.write("Configure daily or weekly automatic project backups.")

    settings = load_settings()
    state = load_state()

    st.subheader("Backup Schedule Settings")

    enabled = st.toggle(
        "Enable Automatic Backups",
        value=settings["enabled"]
    )

    frequency = st.selectbox(
        "Backup Frequency",
        ["Daily", "Weekly"],
        index=0 if settings["frequency"] == "Daily" else 1
    )

    selected_time = st.time_input(
        "Backup Time",
        value=datetime.strptime(
            settings["time"], "%H:%M"
        ).time()
    )

    weekday = settings["weekday"]

    if frequency == "Weekly":
        weekday = st.selectbox(
            "Select Day",
            [
                "Monday", "Tuesday", "Wednesday",
                "Thursday", "Friday", "Saturday", "Sunday"
            ],
            index=[
                "Monday", "Tuesday", "Wednesday",
                "Thursday", "Friday", "Saturday", "Sunday"
            ].index(settings["weekday"])
            if settings["weekday"] in [
                "Monday", "Tuesday", "Wednesday",
                "Thursday", "Friday", "Saturday", "Sunday"
            ] else 0
        )

    keep_backups = st.number_input(
        "Number of Recent Backups to Keep",
        min_value=1,
        max_value=100,
        value=int(settings["keep_backups"])
    )

    if st.button("Save Backup Schedule"):
        new_settings = {
            "enabled": enabled,
            "frequency": frequency,
            "time": selected_time.strftime("%H:%M"),
            "weekday": weekday,
            "keep_backups": int(keep_backups)
        }

        save_settings(new_settings)
        st.success("Backup schedule settings saved!")
        st.rerun()

    st.divider()

    st.subheader("Manual Backup")

    if st.button("Create Backup Now"):
        try:
            backup_path = run_scheduled_backup()
            st.success(f"Backup created: {backup_path.name}")
        except Exception as error:
            st.error(f"Backup failed: {error}")

    st.divider()

    st.subheader("Backup Status")

    current_settings = load_settings()
    current_state = load_state()

    st.write(
        "Automatic Backup:",
        "Enabled" if current_settings["enabled"] else "Disabled"
    )
    st.write("Frequency:", current_settings["frequency"])
    st.write("Scheduled Time:", current_settings["time"])

    if current_settings["frequency"] == "Weekly":
        st.write("Scheduled Day:", current_settings["weekday"])

    st.write(
        "Last Backup:",
        current_state.get("last_backup") or "No backup recorded"
    )
    st.write(
        "Last Run:",
        current_state.get("last_run") or "Not started"
    )

    st.divider()

    st.subheader("Backup History")

    backups = backup_manager.get_backup_files()

    if backups:
        for backup in backups:
            st.write(
                f"📦 {backup.name} "
                f"({backup.stat().st_size / 1024:.2f} KB)"
            )
    else:
        st.info("No backup files available.")

    st.divider()

    st.subheader("Old Backup Cleanup")

    if st.button("Clean Up Old Backups"):
        try:
            deleted = cleanup_old_backups(
                current_settings["keep_backups"]
            )

            if deleted:
                st.success(f"{len(deleted)} old backup(s) deleted.")
            else:
                st.info("No old backups needed to be deleted.")

            st.rerun()
        except Exception as error:
            st.error(f"Cleanup failed: {error}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--run":
        run_scheduler()
    else:
        print("Use this command to start the scheduler:")
        print("python backup_scheduler.py --run")
