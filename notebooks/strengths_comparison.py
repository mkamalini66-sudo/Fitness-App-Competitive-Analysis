
import pandas as pd
import matplotlib.pyplot as plt

# Load competitor scorecard
data = pd.read_csv("data/competitor_scorecard.csv")

# Display research data
print("\n===== STRENGTHS AND LIMITATIONS =====")
print(data[[
    "App_Name",
    "Area",
    "Strength",
    "Limitation",
    "Research_Status"
]].to_string(index=False))

# Count research status
print("\n===== RESEARCH STATUS =====")
status_counts = data.groupby(
    ["App_Name", "Research_Status"]
).size().unstack(fill_value=0)

print(status_counts)

# Create verified and partial research chart
status_counts.plot(
    kind="bar",
    figsize=(10, 6)
)

plt.title("Competitor Research Status Comparison")
plt.xlabel("Fitness Applications")
plt.ylabel("Number of Research Areas")
plt.xticks(rotation=0)
plt.legend(title="Research Status")
plt.tight_layout()

plt.savefig("images/competitor_research_status.png")
plt.show()

# Create feature area comparison
area_counts = data.groupby(
    ["App_Name", "Area"]
).size().unstack(fill_value=0)

print("\n===== RESEARCH AREAS =====")
print(area_counts)

print("\n===== ANALYSIS COMPLETED =====")
