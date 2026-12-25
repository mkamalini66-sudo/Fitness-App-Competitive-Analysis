
import pandas as pd
from pathlib import Path
from datetime import date

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

research_file = DATA_DIR / "verified_research.csv"
scorecard_file = DATA_DIR / "competitor_scorecard.csv"
social_file = DATA_DIR / "social_media_research.csv"
seo_file = REPORT_DIR / "seo_analysis_results.csv"

output_file = REPORT_DIR / "final_competitor_analysis_report.md"

# ==========================================
# 2. LOAD DATA
# ==========================================

if not research_file.exists():
    raise FileNotFoundError("verified_research.csv not found")

research = pd.read_csv(research_file)

scorecard = (
    pd.read_csv(scorecard_file)
    if scorecard_file.exists()
    else pd.DataFrame()
)

social = (
    pd.read_csv(social_file)
    if social_file.exists()
    else pd.DataFrame()
)

seo = (
    pd.read_csv(seo_file)
    if seo_file.exists()
    else pd.DataFrame()
)

# ==========================================
# 3. WORKOUT FEATURE ANALYSIS
# ==========================================

research["Workout_Count"] = research[
    "Workout_Features"
].apply(
    lambda x: len([
        item for item in str(x).split(";")
        if item.strip()
    ])
)

total_apps = len(research)

workout_table = research[
    ["App_Name", "Workout_Count"]
].to_string(index=False)

# ==========================================
# 4. SCORECARD ANALYSIS
# ==========================================

if not scorecard.empty:

    status_summary = scorecard.groupby(
        ["App_Name", "Research_Status"]
    ).size().unstack(fill_value=0)

    status_table = status_summary.to_string()

    verified_count = (
        scorecard["Research_Status"] == "Verified"
    ).sum()

    partial_count = (
        scorecard["Research_Status"] == "Partial"
    ).sum()

    pending_count = (
        scorecard["Research_Status"] == "Pending"
    ).sum()

else:

    status_table = "No scorecard data available."
    verified_count = 0
    partial_count = 0
    pending_count = 0

# ==========================================
# 5. SOCIAL MEDIA ANALYSIS
# ==========================================

if not social.empty and {
    "Company",
    "Platform",
    "Status"
}.issubset(social.columns):

    social_table = social[
        ["Company", "Platform", "Status"]
    ].to_string(index=False)

else:

    social_table = "Social media data not available."

# ==========================================
# 6. SEO ANALYSIS
# ==========================================

if not seo.empty:

    seo_columns = [
        col for col in [
            "Application",
            "Website",
            "Status_Code",
            "Page_Title",
            "Meta_Description",
            "H1_Heading"
        ]
        if col in seo.columns
    ]

    seo_table = seo[seo_columns].to_string(index=False)

else:

    seo_table = "SEO research data not available."

# ==========================================
# 7. BUILD COMPETITOR DETAILS
# ==========================================

competitor_details = []

for _, row in research.iterrows():

    details = f"""
### {row['App_Name']}

- Website: {row['Website']}
- Workout Features: {row['Workout_Features']}
- Number of Listed Features: {row['Workout_Count']}
- Personalization: {row['Personalization']}
- Content Type: {row['Content_Type']}
"""

    competitor_details.append(details)

competitor_text = "\n".join(competitor_details)

# ==========================================
# 8. STRENGTHS AND LIMITATIONS
# ==========================================

if not scorecard.empty:

    comparison_rows = []

    for _, row in scorecard.iterrows():

        comparison_rows.append(
            f"| {row['App_Name']} | "
            f"{row['Area']} | "
            f"{row['Strength']} | "
            f"{row['Limitation']} | "
            f"{row['Research_Status']} |"
        )

    comparison_table = "\n".join(comparison_rows)

else:

    comparison_table = "| No competitor research available |"

# ==========================================
# 9. CONCLUSION
# ==========================================

if total_apps >= 2:

    first_app = research.iloc[0]["App_Name"]
    second_app = research.iloc[1]["App_Name"]

    conclusion = f"""
This project compares {first_app} and {second_app}
using publicly available product information and
the research datasets collected for this study.

The number of listed workout categories, personalization
details, website information and social media research
provide different comparison dimensions.

The results do not establish that one application is
universally better than the other. More usability testing,
subscription verification and user feedback research
would be required for a complete evaluation.
"""

else:

    conclusion = """
The available dataset contains fewer than two applications.
Additional competitor data is required for a full comparison.
"""

# ==========================================
# 10. CREATE FINAL REPORT
# ==========================================

report = f"""
# DIGITAL COMPETITIVE ANALYSIS OF FITNESS APPLICATIONS

## A Comparative Study of Nike Training Club and Freeletics

**Report Date:** {date.today()}

---

# 1. Abstract

This project presents a comparative analysis of two fitness
applications: Nike Training Club and Freeletics.

The study examines workout features, personalization,
website SEO information, social media presence, strengths
and limitations.

Python is used for data processing and analysis, while
Pandas and Matplotlib support data analysis and visualization.
Streamlit is used to create an interactive dashboard.

# 2. Introduction

Fitness applications help users access workout programs,
training guidance and exercise-related content through
digital platforms.

This project studies two applications to understand their
features and digital presence.

# 3. Project Objectives

- Compare the workout features of both applications.
- Study personalization options.
- Examine subscription information.
- Analyze website SEO elements.
- Research official social media accounts.
- Identify strengths and limitations.
- Present findings through charts and a dashboard.

# 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming |
| Pandas | Data processing |
| Matplotlib | Data visualization |
| Streamlit | Interactive dashboard |
| Requests | Website data collection |
| BeautifulSoup | HTML parsing |
| CSV | Research data storage |
| Git and GitHub | Version control |

# 5. Competitor Profiles

{competitor_text}

# 6. Workout Feature Comparison

The following table shows the number of workout categories
listed in the research dataset.

```text
{workout_table}
```

Note: These counts represent listed categories only.
They are not quality or performance scores.

# 7. Website SEO Analysis

The following data was collected through the website
analysis script.

```text
{seo_table}
```

SEO results are technical page observations. They do not
represent complete search engine rankings.

# 8. Social Media Analysis

```text
{social_table}
```

Only verified entries should be treated as confirmed.
Incomplete research must not be used to claim that one
application has a stronger social media presence.

# 9. Strengths and Limitations

| Application | Area | Strength | Limitation | Status |
|---|---|---|---|---|
{comparison_table}

# 10. Research Progress

```text
{status_table}
```

- Verified research areas: {verified_count}
- Partially researched areas: {partial_count}
- Pending research areas: {pending_count}

# 11. Findings and Discussion

The comparison shows that the two applications provide
different workout categories and personalization approaches.

The research dataset allows the features to be organized
and compared systematically.

However, the findings depend on the completeness and
accuracy of the collected information.

# 12. Conclusion

{conclusion}

# 13. Future Scope

The project can be extended through:

- User surveys and feedback collection.
- Hands-on usability testing.
- Subscription price comparison by region.
- More detailed SEO keyword analysis.
- App Store and Play Store review analysis.
- Additional fitness application comparisons.

# 14. Research Sources

Nike Training Club:
https://www.nike.com/ntc-app

Freeletics:
https://www.freeletics.com/

Freeletics FAQ:
https://www.freeletics.com/en/faq/

# 15. Limitations of the Study

- The study focuses on two fitness applications.
- Some research information may change over time.
- Website scraping may not capture dynamically loaded content.
- Social media research may be incomplete.
- User experience conclusions require practical testing.

---

**Project:** Digital Competitive Analysis of Fitness Applications

**Applications:** Nike Training Club and Freeletics

**Project Status:** Research report generated.
"""

# ==========================================
# 11. SAVE REPORT
# ==========================================

with open(
    output_file,
    "w",
    encoding="utf-8"
) as file:

    file.write(report)

# ==========================================
# 12. FINAL OUTPUT
# ==========================================

print("\n====================================")
print(" FINAL PROJECT REPORT GENERATED")
print("====================================")

print("Applications:", total_apps)
print("Verified Research:", verified_count)
print("Partial Research:", partial_count)
print("Pending Research:", pending_count)

print("\nReport saved at:")
print(output_file)

print("\nFINAL REPORT GENERATION COMPLETED!")
