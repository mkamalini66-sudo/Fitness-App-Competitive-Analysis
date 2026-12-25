
import pandas as pd

# ==================================
# DIGITAL COMPETITIVE ANALYSIS
# FITNESS APPLICATIONS
# ==================================

# Step 1: Read CSV file
data = pd.read_csv("data/fitness_apps.csv")


# Step 2: Display complete data
print("\n===== FITNESS APPLICATION DATA =====")

print(data.to_string(index=False))


# Step 3: Display application names
print("\n===== APPLICATION NAMES =====")

for app in data["App_Name"]:
    print(app)


# Step 4: Count total applications
print("\n===== BASIC DATA ANALYSIS =====")

total_apps = data["App_Name"].count()

print("Total Applications:", total_apps)


# Step 5: Find application categories
categories = data["Category"].unique()

print("\nApplication Categories:")

for category in categories:
    print(category)


# Step 6: Display subscription details
print("\n===== SUBSCRIPTION DETAILS =====")

for index, row in data.iterrows():

    print(row["App_Name"], ":", row["Subscription"])


# Step 7: Display workout types
print("\n===== WORKOUT TYPES =====")

for index, row in data.iterrows():

    print("\nApplication:", row["App_Name"])

    print("Workout Types:", row["Workout_Types"])


# Step 8: Project summary
print("\n===== PROJECT SUMMARY =====")

print("Project: Digital Competitive Analysis")

print("Applications Compared:", total_apps)

print("Application 1:", data.iloc[0]["App_Name"])

print("Application 2:", data.iloc[1]["App_Name"])

print("\n===== ANALYSIS COMPLETED =====")
