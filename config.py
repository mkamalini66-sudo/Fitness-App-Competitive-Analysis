
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

PROJECT_NAME = "Fitness App Competitive Analysis"
PROJECT_VERSION = "1.0.0"
PROJECT_AUTHOR = "Kamalini M"

DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
IMAGES_DIR = BASE_DIR / "images"
LOGS_DIR = BASE_DIR / "logs"
NOTEBOOKS_DIR = BASE_DIR / "notebooks"

FITNESS_DATA = DATA_DIR / "fitness_apps.csv"
VERIFIED_DATA = DATA_DIR / "verified_research.csv"
SOCIAL_DATA = DATA_DIR / "social_media_research.csv"
SCORECARD_DATA = DATA_DIR / "competitor_scorecard.csv"

PDF_REPORT = REPORTS_DIR / "Fitness_App_Competitive_Analysis.pdf"

DASHBOARD_TITLE = "Fitness App Competitive Analysis"
DASHBOARD_ICON = "💪"

# Change this to your registered username.
# Only this username can access the Admin Dashboard.
ADMIN_USERNAME = "your_admin_username"

for folder in [
    DATA_DIR,
    REPORTS_DIR,
    IMAGES_DIR,
    LOGS_DIR
]:
    folder.mkdir(parents=True, exist_ok=True)

print("Configuration loaded successfully!")
