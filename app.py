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

# Load main research data
data = pd.read_csv("data/verified_research.csv")

data["Workout_Count"] = data["Workout_Features"].apply(
    lambda x: len(str(x).split(";"))
)

# Dashboard metrics
col1, col2, col3 = st.columns(3)

col1.metric("Applications", len(data))
col2.metric("Nike Features", data.iloc[0]["Workout_Count"])
col3.metric("Freeletics Features", data.iloc[1]["Workout_Count"])

st.divider()

# Workout comparison
st.header("1. Workout Feature Comparison")

fig, ax = plt.subplots(figsize=(9, 5))

ax.bar(data["App_Name"], data["Workout_Count"])
ax.set_title("Fitness App Workout Feature Comparison")
ax.set_xlabel("Applications")
ax.set_ylabel("Number of Listed Features")

st.pyplot(fig)
plt.close(fig)

st.divider()

# Application details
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

# SEO analysis
st.header("3. Website SEO Analysis")

seo_file = "reports/seo_analysis_results.csv"

if os.path.exists(seo_file):
    seo_data = pd.read_csv(seo_file)

    st.dataframe(seo_data, use_container_width=True)

    st.download_button(
        label="Download SEO Research CSV",
        data=seo_data.to_csv(index=False),
        file_name="seo_analysis_results.csv",
        mime="text/csv"
    )
else:
    st.warning("Run seo_analysis.py to generate SEO results.")

st.divider()

# Social media analysis
st.header("4. Social Media Analysis")

social_file = "data/social_media_research.csv"

if os.path.exists(social_file):
    social_data = pd.read_csv(social_file)

    st.dataframe(social_data, use_container_width=True)

    st.download_button(
        label="Download Social Media Research CSV",
        data=social_data.to_csv(index=False),
        file_name="social_media_research.csv",
        mime="text/csv"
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

        st.subheader("Verified Social Media Platform Comparison")
        st.bar_chart(platform_counts)
    else:
        st.info(
            "Social media comparison is currently incomplete. "
            "Verify the official accounts for both applications "
            "before comparing platform counts."
        )
else:
    st.warning("Social media research file not found.")

st.divider()

# Download main research data
st.header("5. Download Project Data")

st.download_button(
    label="Download Main Research CSV",
    data=data.to_csv(index=False),
    file_name="fitness_app_research.csv",
    mime="text/csv"
)

st.divider()

# Project information
st.header("6. Project Information")

st.write("Project: Digital Competitive Analysis")
st.write("Applications: Nike Training Club and Freeletics")
st.write("Technologies: Python, Pandas, Matplotlib, Streamlit")

st.success("Dashboard loaded successfully!")