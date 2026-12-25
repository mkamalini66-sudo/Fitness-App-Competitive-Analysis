
from pathlib import Path
import pandas as pd

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

print("=" * 50)
print("FITNESS APP PROJECT TESTING")
print("=" * 50)

# 1. Check important files
required_files = [
    "app.py",
    "README.md",
    "requirements.txt",
    "data/fitness_apps.csv",
    "data/verified_research.csv",
    "data/social_media_research.csv",
    "data/competitor_scorecard.csv"
]

print("\n1. FILE EXISTENCE TEST")

for file in required_files:
    file_path = BASE_DIR / file

    if file_path.exists():
        print(f"PASS: {file}")
    else:
        print(f"FAIL: {file}")

# 2. Test CSV files
csv_files = [
    "data/fitness_apps.csv",
    "data/verified_research.csv",
    "data/social_media_research.csv",
    "data/competitor_scorecard.csv"
]

print("\n2. CSV DATA TEST")

for file in csv_files:
    file_path = BASE_DIR / file

    try:
        df = pd.read_csv(file_path)

        if df.empty:
            print(f"WARNING: {file} is empty")
        else:
            print(f"PASS: {file} - {len(df)} rows")

    except Exception as error:
        print(f"FAIL: {file} - {error}")

# 3. Check required columns
print("\n3. COLUMN VALIDATION")

checks = {
    "data/fitness_apps.csv": [
        "App_Name", "Website", "Category",
        "Subscription", "Workout_Types"
    ],
    "data/verified_research.csv": [
        "App_Name", "Website", "Official_Source",
        "Workout_Features", "Personalization"
    ],
    "data/social_media_research.csv": [
        "Company", "Platform", "Official_Account",
        "Account_URL", "Status"
    ],
    "data/competitor_scorecard.csv": [
        "App_Name", "Area", "Strength",
        "Limitation", "Evidence_Source", "Research_Status"
    ]
}

for file, expected_columns in checks.items():
    try:
        df = pd.read_csv(BASE_DIR / file)
        missing = [
            col for col in expected_columns
            if col not in df.columns
        ]

        if not missing:
            print(f"PASS: {file}")
        else:
            print(f"FAIL: {file} missing columns: {missing}")

    except Exception as error:
        print(f"FAIL: {file} - {error}")

print("\n" + "=" * 50)
print("PROJECT TESTING COMPLETED")
print("=" * 50)
