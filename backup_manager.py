
import zipfile
from pathlib import Path
from datetime import datetime

import config


# ==========================================
# BACKUP CONFIGURATION
# ==========================================

BACKUP_DIR = config.BASE_DIR / "backups"

BACKUP_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==========================================
# BACKUP EXCLUSIONS
# ==========================================

EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    "backups"
}

EXCLUDED_FILES = {
    "dashboard.log",
    "project.log"
}


# ==========================================
# CREATE PROJECT BACKUP
# ==========================================

def create_project_backup():

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    backup_name = (
        f"Fitness_App_Backup_{timestamp}.zip"
    )

    backup_path = BACKUP_DIR / backup_name

    project_root = config.BASE_DIR

    try:

        with zipfile.ZipFile(
            backup_path,
            "w",
            zipfile.ZIP_DEFLATED
        ) as zip_file:

            for file_path in project_root.rglob("*"):

                if not file_path.is_file():
                    continue

                relative_path = file_path.relative_to(
                    project_root
                )

                if any(
                    part in EXCLUDED_DIRS
                    for part in relative_path.parts
                ):
                    continue

                if file_path.name in EXCLUDED_FILES:
                    continue

                if file_path == backup_path:
                    continue

                zip_file.write(
                    file_path,
                    relative_path
                )

        return backup_path

    except Exception:

        if backup_path.exists():
            backup_path.unlink()

        raise


# ==========================================
# LIST AVAILABLE BACKUPS
# ==========================================

def get_backup_files():

    BACKUP_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    backup_files = sorted(
        BACKUP_DIR.glob("*.zip"),
        key=lambda file: file.stat().st_mtime,
        reverse=True
    )

    return backup_files


# ==========================================
# DELETE OLD BACKUP
# ==========================================

def delete_backup(filename):

    backup_path = BACKUP_DIR / filename

    if (
        backup_path.exists()
        and backup_path.suffix.lower() == ".zip"
        and backup_path.parent.resolve() == BACKUP_DIR.resolve()
    ):

        backup_path.unlink()
        return True

    return False


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    print("Creating project backup...")

    backup = create_project_backup()

    print("Backup created successfully!")
    print("Location:", backup)
