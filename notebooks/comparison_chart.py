
import pandas as pd
import matplotlib.pyplot as plt

data = pd.read_csv("data/fitness_apps.csv")

apps = data["App_Name"]

workout_counts = data["Workout_Types"].apply(
    lambda x: len(x.split(";"))
)

plt.figure(figsize=(10, 6))

plt.bar(apps, workout_counts)

plt.title("Fitness Applications Comparison")
plt.xlabel("Fitness Applications")
plt.ylabel("Number of Workout Types")

for i, value in enumerate(workout_counts):
    plt.text(i, value, str(value), ha="center")

plt.savefig("images/fitness_comparison.png")

plt.show()

print("Comparison chart created successfully!")
