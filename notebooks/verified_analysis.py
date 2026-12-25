
import pandas as pd
import matplotlib.pyplot as plt

# Load research dataset
data = pd.read_csv("data/verified_research.csv")

print("\n===== VERIFIED FITNESS APP RESEARCH =====")
print(data.to_string(index=False))

# Count workout features
data["Workout_Count"] = data["Workout_Features"].apply(
    lambda x: len(x.split(";"))
)

print("\n===== WORKOUT FEATURE COMPARISON =====")
print(data[["App_Name", "Workout_Count"]].to_string(index=False))

# Compare workout features
plt.figure(figsize=(9, 5))

plt.bar(
    data["App_Name"],
    data["Workout_Count"]
)

plt.title("Fitness App Workout Feature Comparison")
plt.xlabel("Fitness Applications")
plt.ylabel("Number of Listed Features")

plt.tight_layout()

plt.savefig("images/verified_workout_comparison.png")

plt.show()

# Print personalization details
print("\n===== PERSONALIZATION COMPARISON =====")

for index, row in data.iterrows():
    print(row["App_Name"], ":", row["Personalization"])

print("\n===== ANALYSIS COMPLETED =====")
