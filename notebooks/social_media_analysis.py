
import pandas as pd
import matplotlib.pyplot as plt

data = {
    "Platform": ["Instagram", "YouTube", "Facebook", "TikTok"],
    "Nike Training Club": [1, 1, 1, 0],
    "Freeletics": [1, 1, 1, 1]
}

df = pd.DataFrame(data)

print("===== SOCIAL MEDIA PLATFORM COMPARISON =====")
print(df.to_string(index=False))

df.set_index("Platform").plot(
    kind="bar",
    figsize=(10, 6)
)

plt.title("Social Media Platform Comparison")
plt.xlabel("Platforms")
plt.ylabel("Presence (1 = Yes, 0 = No)")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("images/social_media_comparison.png")
plt.show()

print("Social media analysis completed!")
