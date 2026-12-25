
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Fitness App Analysis",
    page_icon="🏋️",
    layout="wide"
)

st.title("Fitness Application Competitive Analysis")
st.subheader("Nike Training Club vs Freeletics")

# Load dataset
data = pd.read_csv("data/verified_research.csv")

# Calculate workout counts
data["Workout_Count"] = data["Workout_Features"].apply(
    lambda x: len(x.split(";"))
)

# Dashboard metrics
col1, col2, col3 = st.columns(3)

col1.metric("Applications Compared", len(data))
col2.metric("Nike Workout Features", data.iloc[0]["Workout_Count"])
col3.metric("Freeletics Workout Features", data.iloc[1]["Workout_Count"])

st.divider()

# Application details
st.header("Application Details")

selected_app = st.selectbox(
    "Select an Application",
    data["App_Name"]
)

app = data[data["App_Name"] == selected_app].iloc[0]

st.write("**Website:**", app["Website"])
st.write("**Workout Features:**", app["Workout_Features"])
st.write("**Personalization:**", app["Personalization"])
st.write("**Content Type:**", app["Content_Type"])

st.divider()

# Comparison chart
st.header("Workout Feature Comparison")

fig, ax = plt.subplots(figsize=(9, 5))

ax.bar(data["App_Name"], data["Workout_Count"])

ax.set_xlabel("Fitness Applications")
ax.set_ylabel("Number of Listed Features")
ax.set_title("Nike vs Freeletics")

st.pyplot(fig)

st.success("Dashboard loaded successfully!")
