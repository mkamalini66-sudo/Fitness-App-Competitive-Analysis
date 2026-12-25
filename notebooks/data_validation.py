from pathlib import Path
import pandas as pd
import sys

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(BASE_DIR))

import config

REPORTS_DIR = config.REPORTS_DIR
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. CSV FILES AND REQUIRED COLUMNS
# ==========================================

validation_rules = {
    "fitness_apps.csv": {
        "path": config.FITNESS_DATA,
        "columns": [
            "App_Name",
            "Website",
            "Category",
            "Subscription",
            "Workout_Types"
        ]
    },

    "verified_research.csv": {
        "path": config.VERIFIED_DATA,
        "columns": [
            "App_Name",
            "Website",
            "Official_Source",
            "Workout_Features",
            "Personalization"
        ]
    },

    "social_media_research.csv": {
        "path": config.SOCIAL_DATA,
        "columns": [
            "Company",
            "Platform",
            "Official_Account",
            "Account_URL",
            "Status"
        ]
    },

    "competitor_scorecard.csv": {
        "path": config.SCORECARD_DATA,
        "columns": [
            "App_Name",
            "Area",
            "Strength",
            "Limitation",
            "Evidence_Source",
            "Research_Status"
        ]
    }
}

# ==========================================
# 3. VALIDATION FUNCTION
# ==========================================

results = []

def validate_csv(file_name, file_path, required_columns):

    print("\n" + "=" * 50)
    print("Checking:", file_name)
    print("=" * 50)

    if not file_path.exists():

        print("FAIL: File not found")

        results.append({
            "File": file_name,
            "Status": "FAIL",
            "Rows": 0,
            "Missing_Columns": "File not found",
            "Missing_Values": 0,
            "Duplicate_Rows": 0
        })

        return

    try:

        df = pd.read_csv(file_path)

        # Check empty file
        if df.empty:
            print("WARNING: CSV file is empty")

        else:
            print("PASS: CSV file loaded")
            print("Total rows:", len(df))

        # Check required columns
        missing_columns = [
            column for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            print("FAIL: Missing columns:", missing_columns)
        else:
            print("PASS: All required columns available")

        # Check missing values
        missing_values = int(df.isnull().sum().sum())

        if missing_values == 0:
            print("PASS: No missing values")
        else:
            print("WARNING: Missing values:", missing_values)

        # Check duplicate rows
        duplicate_rows = int(df.duplicated().sum())

        if duplicate_rows == 0:
            print("PASS: No duplicate rows")
        else:
            print("WARNING: Duplicate rows:", duplicate_rows)

        # Final status
        if not df.empty and not missing_columns:
            status = "PASS"
        else:
            status = "FAIL"

        results.append({
            "File": file_name,
            "Status": status,
            "Rows": len(df),
            "Missing_Columns": ", ".join(missing_columns) if missing_columns else "None",
            "Missing_Values": missing_values,
            "Duplicate_Rows": duplicate_rows
        })

    except Exception as error:

        print("FAIL: Error reading CSV:", error)

        results.append({
            "File": file_name,
            "Status": "FAIL",
            "Rows": 0,
            "Missing_Columns": str(error),
            "Missing_Values": 0,
            "Duplicate_Rows": 0
        })


# ==========================================
# 4. RUN ALL VALIDATIONS
# ==========================================

print("\nFITNESS APP DATA VALIDATION")
print("=" * 50)

for file_name, rules in validation_rules.items():

    validate_csv(
        file_name,
        rules["path"],
        rules["columns"]
    )

# ==========================================
# 5. GENERATE VALIDATION REPORT
# ==========================================

report_df = pd.DataFrame(results)

report_path = REPORTS_DIR / "data_validation_report.csv"

report_df.to_csv(report_path, index=False)

print("\n" + "=" * 50)
print("FINAL VALIDATION SUMMARY")
print("=" * 50)

print(report_df.to_string(index=False))

passed = sum(
    result["Status"] == "PASS"
    for result in results
)

failed = sum(
    result["Status"] == "FAIL"
    for result in results
)

print("\nTotal files checked:", len(results))
print("Passed:", passed)
print("Failed:", failed)

print("\nValidation report saved at:")
print(report_path)

print("\nDATA VALIDATION COMPLETED")
