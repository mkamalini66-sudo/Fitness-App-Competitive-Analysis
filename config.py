
from pathlib import Path

# =====================================
# PROJECT CONFIGURATION
# =====================================

BASE_DIR = Path(__file__).resolve().parent

# Project Information
PROJECT_NAME = "Fitness App Competitive Analysis"
PROJECT_VERSION = "1.0.0"
PROJECT_AUTHOR = "Kamalini M"

# =====================================
# FOLDER PATHS
# =====================================

DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
IMAGES_DIR = BASE_DIR / "images"
LOGS_DIR = BASE_DIR / "logs"
NOTEBOOKS_DIR = BASE_DIR / "notebooks"

# =====================================
# DATA FILE PATHS
# =====================================

FITNESS_DATA = DATA_DIR / "fitness_apps.csv"
VERIFIED_DATA = DATA_DIR / "verified_research.csv"
SOCIAL_DATA = DATA_DIR / "social_media_research.csv"
SCORECARD_DATA = DATA_DIR / "competitor_scorecard.csv"

# =====================================
# REPORT FILE PATHS
# =====================================

PDF_REPORT = REPORTS_DIR / "Fitness_App_Competitive_Analysis.pdf"

# =====================================
# DASHBOARD SETTINGS
# =====================================

DASHBOARD_TITLE = "Fitness App Competitive Analysis"
DASHBOARD_ICON = "💪"

# =====================================
# CREATE DIRECTORIES
# =====================================

for folder in [
    DATA_DIR,
    REPORTS_DIR,
    IMAGES_DIR,
    LOGS_DIR
]:
    folder.mkdir(parents=True, exist_ok=True)

print("Configuration loaded successfully!")
print("Project:", PROJECT_NAME)
print("Version:", PROJECT_VERSION)
print("Logs Directory:", LOGS_DIR)
