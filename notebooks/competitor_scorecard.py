
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "competitor_scorecard.csv"
IMAGE_DIR = BASE_DIR / "images"
IMAGE_FILE = IMAGE_DIR / "competitor_scorecard.png"

# Create images folder if it does not exist
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

# Load competitor scorecard
data = pd.read_csv(DATA_FILE)

print("\n===== COMPETITOR SCORECARD =====")
print(data.to_string(index=False))

print("\n===== APP-WISE RESEARCH STATUS =====")

for app in data["App_Name"].unique():
    app_data = data[data["App_Name"] == app]

    completed = (app_data["Research_Status"] == "Verified").sum()
    total = len(app_data)

    print("\nApplication:", app)
    print("Completed Research:", completed)
    print("Total Research Areas:", total)
    print("Pending Research:", total - completed)

print("\n===== RESEARCH SUMMARY =====")

pending = data[data["Research_Status"] != "Verified"]

print("Total Research Areas:", len(data))
print("Pending Areas:", len(pending))

# Prepare chart data
status_counts = (
    data.groupby(["App_Name", "Research_Status"])
    .size()
    .unstack(fill_value=0)
)

# Generate chart
ax = status_counts.plot(
    kind="bar",
    stacked=True,
    figsize=(10, 6),
    width=0.6
)

plt.title("Competitor Research Status Comparison")
plt.xlabel("Fitness Applications")
plt.ylabel("Number of Research Areas")
plt.xticks(rotation=0)
plt.legend(title="Research Status")
plt.tight_layout()

# Save chart image
plt.savefig(IMAGE_FILE, dpi=300, bbox_inches="tight")
plt.close()

print("\nChart saved successfully:", IMAGE_FILE)
print("\n===== SCORECARD ANALYSIS COMPLETED =====")
