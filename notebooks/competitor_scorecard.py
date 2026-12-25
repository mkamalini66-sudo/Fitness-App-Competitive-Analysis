import pandas as pd

# Load competitor scorecard
data = pd.read_csv("data/competitor_scorecard.csv")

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

print("\n===== SCORECARD ANALYSIS COMPLETED =====")