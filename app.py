
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Fitness App Competitive Analysis",
    page_icon="🏋️",
    layout="wide"
)

st.title("Fitness Application Competitive Analysis")

st.subheader("Nike Training Club vs Freeletics")

st.markdown(
    """
    This project compares two fitness applications
    based on workout features, website SEO,
    social media presence, and competitor research.
    """
)

# ==========================================
# 2. PROJECT FILE PATHS
# ==========================================

research_file = "data/verified_research.csv"
scorecard_file = "data/competitor_scorecard.csv"
seo_file = "reports/seo_analysis_results.csv"
social_file = "data/social_media_research.csv"

# ==========================================
# 3. LOAD MAIN RESEARCH DATA
# ==========================================

if not os.path.exists(research_file):
    st.error("Main research file not found: " + research_file)
    st.stop()

data = pd.read_csv(research_file)

if data.empty:
    st.error("Main research file is empty.")
    st.stop()

required_columns = [
    "App_Name",
    "Website",
    "Workout_Features",
    "Personalization",
    "Content_Type"
]

missing_columns = [
    col for col in required_columns
    if col not in data.columns
]

if missing_columns:
    st.error(f"Missing columns in research CSV: {missing_columns}")
    st.stop()

data["Workout_Count"] = data["Workout_Features"].apply(
    lambda x: len([
        item for item in str(x).split(";")
        if item.strip()
    ])
)

# ==========================================
# 4. PROJECT OVERVIEW
# ==========================================

st.header("Project Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Applications",
    len(data)
)

col2.metric(
    "Nike Workout Features",
    int(data.iloc[0]["Workout_Count"])
)

if len(data) > 1:
    col3.metric(
        "Freeletics Workout Features",
        int(data.iloc[1]["Workout_Count"])
    )
else:
    col3.metric("Second Application", "Not available")

st.divider()

# ==========================================
# 5. WORKOUT FEATURE COMPARISON
# ==========================================

st.header("1. Workout Feature Comparison")

fig, ax = plt.subplots(figsize=(9, 5))

ax.bar(
    data["App_Name"],
    data["Workout_Count"]
)

ax.set_title("Fitness Application Workout Comparison")
ax.set_xlabel("Applications")
ax.set_ylabel("Number of Listed Workout Features")

plt.xticks(rotation=0)
plt.tight_layout()

st.pyplot(fig)
plt.close(fig)

st.caption(
    "Counts represent the number of workout categories "
    "listed in the research dataset, not overall app quality."
)

st.divider()

# ==========================================
# 6. APPLICATION DETAILS
# ==========================================

st.header("2. Application Details")

selected_app = st.selectbox(
    "Select Fitness Application",
    data["App_Name"].tolist()
)

app = data[
    data["App_Name"] == selected_app
].iloc[0]

st.subheader(selected_app)

st.write("Website:", app["Website"])

st.write(
    "Workout Features:",
    app["Workout_Features"]
)

st.write(
    "Personalization:",
    app["Personalization"]
)

st.write(
    "Content Type:",
    app["Content_Type"]
)

st.divider()

# ==========================================
# 7. SEO ANALYSIS
# ==========================================

st.header("3. Website SEO Analysis")

if os.path.exists(seo_file):

    seo_data = pd.read_csv(seo_file)

    if not seo_data.empty:

        st.dataframe(
            seo_data,
            width="stretch"
        )

        st.download_button(
            label="Download SEO Research CSV",
            data=seo_data.to_csv(index=False),
            file_name="seo_analysis_results.csv",
            mime="text/csv"
        )

    else:
        st.info("SEO research file is empty.")

else:
    st.warning(
        "SEO results not found. Run seo_analysis.py first."
    )

st.divider()

# ==========================================
# 8. SOCIAL MEDIA ANALYSIS
# ==========================================

st.header("4. Social Media Analysis")

if os.path.exists(social_file):

    social_data = pd.read_csv(social_file)

    if not social_data.empty:

        st.dataframe(
            social_data,
            width="stretch"
        )

        st.download_button(
            label="Download Social Media CSV",
            data=social_data.to_csv(index=False),
            file_name="social_media_research.csv",
            mime="text/csv"
        )

        if {"Company", "Status", "Platform"}.issubset(
            social_data.columns
        ):

            company_status = social_data.groupby(
                "Company"
            )["Status"].apply(
                lambda values: (values == "Verified").all()
            )

            if len(company_status) >= 2 and company_status.all():

                verified_data = social_data[
                    social_data["Status"] == "Verified"
                ]

                platform_counts = verified_data.groupby(
                    "Company"
                )["Platform"].nunique()

                st.subheader("Verified Social Media Comparison")

                st.bar_chart(platform_counts)

            else:
                st.info(
                    "Social media research is incomplete. "
                    "Verify official accounts for both apps "
                    "before comparing platform counts."
                )

    else:
        st.info("Social media research file is empty.")

else:
    st.warning("Social media research file not found.")

st.divider()

# ==========================================
# 9. COMPETITOR SCORECARD
# ==========================================

st.header("5. Competitor Scorecard")

if os.path.exists(scorecard_file):

    scorecard = pd.read_csv(scorecard_file)

    if not scorecard.empty:

        st.dataframe(
            scorecard,
            width="stretch"
        )

        st.subheader("Research Progress")

        if {
            "App_Name",
            "Research_Status",
            "Area"
        }.issubset(scorecard.columns):

            progress = scorecard.pivot_table(
                index="App_Name",
                columns="Research_Status",
                values="Area",
                aggfunc="count",
                fill_value=0
            )

            st.dataframe(
                progress,
                width="stretch"
            )

            st.download_button(
                label="Download Competitor Scorecard",
                data=scorecard.to_csv(index=False),
                file_name="competitor_scorecard.csv",
                mime="text/csv"
            )

    else:
        st.info("Competitor scorecard is empty.")

else:
    st.warning("Competitor scorecard file not found.")

st.divider()

# ==========================================
# 10. STRENGTHS AND LIMITATIONS
# ==========================================

st.header("6. Strengths and Limitations")

if os.path.exists(scorecard_file):

    scorecard = pd.read_csv(scorecard_file)

    required_scorecard_columns = [
        "App_Name",
        "Area",
        "Strength",
        "Limitation",
        "Research_Status",
        "Evidence_Source"
    ]

    if all(
        col in scorecard.columns
        for col in required_scorecard_columns
    ):

        selected_company = st.selectbox(
            "Choose Application",
            scorecard["App_Name"].dropna().unique(),
            key="scorecard_app"
        )

        selected_data = scorecard[
            scorecard["App_Name"] == selected_company
        ]

        for _, row in selected_data.iterrows():

            with st.expander(str(row["Area"])):

                st.write("Strength:")
                st.write(row["Strength"])

                st.write("Limitation:")
                st.write(row["Limitation"])

                st.write("Research Status:")
                st.write(row["Research_Status"])

                st.write("Evidence Source:")
                st.write(row["Evidence_Source"])

    else:
        st.warning("Scorecard columns are incomplete.")

st.divider()

# ==========================================
# 11. RESEARCH STATUS CHART
# ==========================================

st.header("7. Research Status Comparison")

if os.path.exists(scorecard_file):

    scorecard = pd.read_csv(scorecard_file)

    if {
        "App_Name",
        "Research_Status",
        "Area"
    }.issubset(scorecard.columns):

        status_counts = scorecard.pivot_table(
            index="App_Name",
            columns="Research_Status",
            values="Area",
            aggfunc="count",
            fill_value=0
        )

        fig, ax = plt.subplots(figsize=(9, 5))

        status_counts.plot(
            kind="bar",
            ax=ax
        )

        ax.set_title("Competitor Research Status")
        ax.set_xlabel("Applications")
        ax.set_ylabel("Number of Research Areas")

        plt.xticks(rotation=0)
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

st.divider()

# ==========================================
# 12. DOWNLOAD PROJECT DATA
# ==========================================

st.header("8. Download Project Data")

st.download_button(
    label="Download Main Research CSV",
    data=data.to_csv(index=False),
    file_name="fitness_app_research.csv",
    mime="text/csv"
)

if os.path.exists(scorecard_file):

    st.download_button(
        label="Download Full Competitor Scorecard",
        data=pd.read_csv(scorecard_file).to_csv(index=False),
        file_name="competitor_scorecard.csv",
        mime="text/csv"
    )

st.divider()

# ==========================================
# 13. PROJECT INFORMATION
# ==========================================

st.header("9. Project Information")

st.write("Project: Digital Competitive Analysis")

st.write("Application 1: Nike Training Club")

st.write("Application 2: Freeletics")

st.write(
    "Technologies: Python, Pandas, Matplotlib, Streamlit"
)

st.write("Project Type: Competitive Research and Data Analysis")

st.success("Dashboard loaded successfully!")

st.caption("Developed as an academic competitive analysis project.")
