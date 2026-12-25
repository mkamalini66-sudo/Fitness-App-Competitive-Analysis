
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

st.set_page_config(
    page_title="Fitness App Analysis",
    page_icon="🏋️",
    layout="wide"
)

st.title("Fitness Application Competitive Analysis")
st.subheader("Nike Training Club vs Freeletics")

# 1. Main research data
data = pd.read_csv("data/verified_research.csv")

data["Workout_Count"] = data["Workout_Features"].apply(
    lambda x: len(str(x).split(";"))
)

col1, col2, col3 = st.columns(3)
col1.metric("Applications", len(data))
col2.metric("Nike Features", data.iloc[0]["Workout_Count"])
col3.metric("Freeletics Features", data.iloc[1]["Workout_Count"])

st.divider()

# 2. Workout comparison
st.header("1. Workout Feature Comparison")

fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(data["App_Name"], data["Workout_Count"])
ax.set_title("Workout Feature Comparison")
ax.set_ylabel("Number of Listed Features")
st.pyplot(fig)
plt.close(fig)

st.divider()

# 3. Application details
st.header("2. Application Details")

selected_app = st.selectbox(
    "Select Application",
    data["App_Name"]
)

app = data[data["App_Name"] == selected_app].iloc[0]

st.write("Website:", app["Website"])
st.write("Workout Features:", app["Workout_Features"])
st.write("Personalization:", app["Personalization"])
st.write("Content Type:", app["Content_Type"])

st.divider()

# 4. SEO analysis
st.header("3. Website SEO Analysis")

seo_file = "reports/seo_analysis_results.csv"

if os.path.exists(seo_file):
    seo_data = pd.read_csv(seo_file)
    st.dataframe(seo_data, use_container_width=True)

    st.download_button(
        "Download SEO CSV",
        seo_data.to_csv(index=False),
        "seo_analysis_results.csv",
        "text/csv"
    )
else:
    st.warning("SEO research file not found.")

st.divider()

# 5. Social media research
st.header("4. Social Media Analysis")

social_file = "data/social_media_research.csv"

if os.path.exists(social_file):
    social_data = pd.read_csv(social_file)
    st.dataframe(social_data, use_container_width=True)

    st.download_button(
        "Download Social Media CSV",
        social_data.to_csv(index=False),
        "social_media_research.csv",
        "text/csv"
    )

    completed = social_data.groupby("Company")["Status"].apply(
        lambda x: (x == "Verified").all()
    )

    if len(completed) == 2 and completed.all():
        platform_counts = (
            social_data[social_data["Status"] == "Verified"]
            .groupby("Company")["Platform"]
            .nunique()
        )
        st.subheader("Verified Platform Comparison")
        st.bar_chart(platform_counts)
    else:
        st.info(
            "Comparison pending: verify official accounts for both apps."
        )
else:
    st.warning("Social media research file not found.")

st.divider()

# 6. Competitor scorecard
st.header("5. Competitor Scorecard")

scorecard_file = "data/competitor_scorecard.csv"

if os.path.exists(scorecard_file):
    scorecard = pd.read_csv(scorecard_file)

    st.dataframe(scorecard, use_container_width=True)

    st.subheader("Research Progress")

    progress = scorecard.groupby("App_Name")["Research_Status"].apply(
        lambda x: (x == "Verified").sum()
    )

    total = scorecard.groupby("App_Name")["Research_Status"].count()

    progress_data = pd.DataFrame({
        "Verified Areas": progress,
        "Total Areas": total
    })

    progress_data["Pending Areas"] = (
        progress_data["Total Areas"] - progress_data["Verified Areas"]
    )

    st.dataframe(progress_data, use_container_width=True)

    st.download_button(
        "Download Competitor Scorecard",
        scorecard.to_csv(index=False),
        "competitor_scorecard.csv",
        "text/csv"
    )
else:
    st.warning("Create data/competitor_scorecard.csv first.")

st.divider()

# 7. Main research download
st.header("6. Download Project Data")

st.download_button(
    "Download Main Research CSV",
    data.to_csv(index=False),
    "fitness_app_research.csv",
    "text/csv"
)

st.divider()

# 8. Project information
st.header("7. Project Information")

st.write("Project: Digital Competitive Analysis")
st.write("Applications: Nike Training Club and Freeletics")
st.write("Technologies: Python, Pandas, Matplotlib, Streamlit")

st.success("Dashboard loaded successfully!")
