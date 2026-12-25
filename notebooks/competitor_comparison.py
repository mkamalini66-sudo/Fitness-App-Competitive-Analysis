
import pandas as pd
import matplotlib.pyplot as plt

# Load research data
data = pd.read_csv("data/verified_research.csv")

print("\n===== COMPETITOR COMPARISON =====")

for index, row in data.iterrows():
    print("\nApplication:", row["App_Name"])
    print("Workout Features:", row["Workout_Features"])
    print("Personalization:", row["Personalization"])
    print("Content Type:", row["Content_Type"])

# Count workout features
data["Workout_Count"] = data["Workout_Features"].apply(
    lambda x: len(x.split(";"))
)

print("\n===== FINAL COMPARISON =====")
print(data[["App_Name", "Workout_Count"]].to_string(index=False))

# Plot comparison
plt.figure(figsize=(9, 5))

plt.bar(data["App_Name"], data["Workout_Count"])

plt.title("Nike vs Freeletics - Competitor Analysis")
plt.xlabel("Applications")
plt.ylabel("Workout Features")

plt.tight_layout()
plt.savefig("images/competitor_comparison.png")
plt.show()

print("\nCOMPETITOR COMPARISON COMPLETED!")
