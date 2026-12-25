
import pandas as pd
import matplotlib.pyplot as plt

data = pd.read_csv("data/social_media_research.csv")

print("\n===== SOCIAL MEDIA RESEARCH =====")
print(data.to_string(index=False))

# Count verified accounts
verified = data[data["Status"] == "Verified"]

counts = verified.groupby("Company")["Platform"].nunique()

print("\n===== VERIFIED PLATFORM COUNTS =====")
print(counts)

# Create chart
counts.plot(kind="bar", figsize=(8, 5))

plt.title("Verified Social Media Platform Count")
plt.xlabel("Company")
plt.ylabel("Verified Platforms")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("images/verified_social_media.png")
plt.show()

# Save analysis
verified.to_csv(
    "reports/verified_social_media_results.csv",
    index=False
)

print("\nSOCIAL MEDIA RESEARCH COMPLETED!")
