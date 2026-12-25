import streamlit as st
import pandas as pd
import logging
from pathlib import Path
import config

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title=config.DASHBOARD_TITLE,
    page_icon=config.DASHBOARD_ICON,
    layout="wide"
)

# ---------------- LOGGING ----------------
config.LOGS_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(config.LOGS_DIR / "dashboard.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ---------------- LOAD DATA ----------------
def load_csv(file_path):
    try:
        if Path(file_path).exists():
            return pd.read_csv(file_path)
        return pd.DataFrame()
    except Exception as error:
        logging.error(f"Error loading {file_path}: {error}")
        return pd.DataFrame()


fitness_df = load_csv(config.FITNESS_DATA)
verified_df = load_csv(config.VERIFIED_DATA)
social_df = load_csv(config.SOCIAL_DATA)
scorecard_df = load_csv(config.SCORECARD_DATA)

seo_df = load_csv(config.REPORTS_DIR / "seo_analysis_results.csv")
validation_df = load_csv(config.REPORTS_DIR / "data_validation_report.csv")


# ---------------- HELPER FUNCTIONS ----------------
def get_workouts(value):
    if pd.isna(value):
        return []
    return [
        item.strip()
        for item in str(value).split(";")
        if item.strip()
    ]


def get_workout_count(value):
    return len(get_workouts(value))


# ---------------- DASHBOARD TITLE ----------------
st.title("💪 Fitness App Competitive Analysis")
st.write(
    "A comparative study of Nike Training Club and Freeletics."
)

st.divider()

if fitness_df.empty:
    st.error("Fitness application data not found.")
    st.info("Check data/fitness_apps.csv")
    st.stop()


# ---------------- SEARCH AND FILTER ----------------
st.header("🔎 Search & Filter Applications")

col1, col2 = st.columns(2)

with col1:
    search_text = st.text_input(
        "Search application",
        placeholder="Nike or Freeletics"
    )

with col2:
    if "Category" in fitness_df.columns:
        categories = sorted(
            fitness_df["Category"].dropna().unique().tolist()
        )
        selected_categories = st.multiselect(
            "Filter by category",
            categories,
            default=categories
        )
    else:
        selected_categories = []

filtered_df = fitness_df.copy()

if search_text:
    mask = filtered_df.astype(str).apply(
        lambda column: column.str.contains(
            search_text,
            case=False,
            na=False
        )
    ).any(axis=1)

    filtered_df = filtered_df[mask]

if "Category" in filtered_df.columns:
    filtered_df = filtered_df[
        filtered_df["Category"].isin(selected_categories)
    ]

st.success(f"Found {len(filtered_df)} application(s).")

st.dataframe(
    filtered_df,
    width="stretch",
    hide_index=True
)

st.divider()


# ---------------- PROJECT OVERVIEW ----------------
st.header("📊 Project Overview")

total_apps = len(fitness_df)

if "Workout_Types" in fitness_df.columns:
    total_workouts = sum(
        get_workout_count(value)
        for value in fitness_df["Workout_Types"]
    )
else:
    total_workouts = 0

col1, col2, col3 = st.columns(3)

col1.metric("Total Applications", total_apps)
col2.metric("Workout Categories Listed", total_workouts)
col3.metric("Filtered Applications", len(filtered_df))

st.divider()


# ---------------- COMPARISON SUMMARY ----------------
st.header("⚖️ Application Comparison Summary")

required_columns = [
    "App_Name",
    "Subscription",
    "Workout_Types"
]

if all(column in fitness_df.columns for column in required_columns):

    comparison_df = fitness_df[
        ["App_Name", "Subscription", "Workout_Types"]
    ].copy()

    comparison_df["Workout Category Count"] = (
        comparison_df["Workout_Types"].apply(get_workout_count)
    )

    comparison_df["Workout Categories"] = (
        comparison_df["Workout_Types"].apply(
            lambda value: ", ".join(get_workouts(value))
        )
    )

    comparison_display = comparison_df[
        [
            "App_Name",
            "Subscription",
            "Workout Category Count",
            "Workout Categories"
        ]
    ]

    st.dataframe(
        comparison_display,
        width="stretch",
        hide_index=True
    )

    st.subheader("Workout Category Comparison")

    chart_df = comparison_df[
        ["App_Name", "Workout Category Count"]
    ].set_index("App_Name")

    st.bar_chart(chart_df)

else:
    st.warning("Required comparison columns are missing.")

st.divider()


# ---------------- AUTOMATIC INSIGHTS ----------------
st.header("💡 Automatic Project Insights")

if all(column in fitness_df.columns for column in required_columns):

    for _, row in comparison_df.iterrows():

        st.subheader(f"📱 {row['App_Name']}")

        st.write(
            f"**Subscription:** {row['Subscription']}"
        )

        st.write(
            f"**Workout categories listed:** "
            f"{row['Workout Category Count']}"
        )

        st.write(
            f"**Available categories:** "
            f"{row['Workout Categories']}"
        )

    if len(comparison_df) >= 2:

        first_app = comparison_df.iloc[0]
        second_app = comparison_df.iloc[1]

        first_count = first_app["Workout Category Count"]
        second_count = second_app["Workout Category Count"]

        st.subheader("📌 Comparison Finding")

        if first_count > second_count:
            st.info(
                f"{first_app['App_Name']} has more listed workout "
                f"categories in this dataset."
            )

        elif second_count > first_count:
            st.info(
                f"{second_app['App_Name']} has more listed workout "
                f"categories in this dataset."
            )

        else:
            st.info(
                "Both applications have the same number of "
                "listed workout categories in this dataset."
            )

        st.caption(
            "These findings compare the dataset only. "
            "A higher category count does not prove better app quality."
        )

st.divider()


# ---------------- VERIFIED RESEARCH ----------------
st.header("✅ Verified Research")

if not verified_df.empty:
    st.dataframe(
        verified_df,
        width="stretch",
        hide_index=True
    )
else:
    st.info("Verified research data is not available.")

st.divider()


# ---------------- SOCIAL MEDIA ----------------
st.header("📱 Social Media Research")

if not social_df.empty:
    st.dataframe(
        social_df,
        width="stretch",
        hide_index=True
    )

    if "Status" in social_df.columns:
        status_counts = social_df["Status"].fillna(
            "Unknown"
        ).value_counts()

        st.subheader("Social Media Research Status")
        st.bar_chart(status_counts)
else:
    st.info("Social media research data is not available.")

st.divider()


# ---------------- SCORECARD ----------------
st.header("📋 Competitor Scorecard")

if not scorecard_df.empty:
    st.dataframe(
        scorecard_df,
        width="stretch",
        hide_index=True
    )
else:
    st.info("Competitor scorecard is not available.")

st.divider()


# ---------------- SEO ANALYSIS ----------------
st.header("🌐 SEO Analysis")

if not seo_df.empty:
    st.dataframe(
        seo_df,
        width="stretch",
        hide_index=True
    )
else:
    st.info("SEO analysis report is not available.")

st.divider()


# ---------------- DATA VALIDATION ----------------
st.header("🧪 Data Validation Report")

if not validation_df.empty:
    st.dataframe(
        validation_df,
        width="stretch",
        hide_index=True
    )
else:
    st.info("Data validation report is not available.")

st.divider()


# ---------------- PDF DOWNLOAD ----------------
st.header("📄 Download Project Report")

pdf_path = config.PDF_REPORT

if pdf_path.exists():
    with open(pdf_path, "rb") as pdf_file:
        st.download_button(
            label="Download PDF Report",
            data=pdf_file,
            file_name="Fitness_App_Competitive_Analysis.pdf",
            mime="application/pdf"
        )
else:
    st.warning("PDF report is not available yet.")

st.divider()


# ---------------- PROJECT INFORMATION ----------------
st.header("ℹ️ Project Information")

st.write(f"**Project:** {config.PROJECT_NAME}")
st.write(f"**Version:** {config.PROJECT_VERSION}")
st.write(f"**Author:** {config.PROJECT_AUTHOR}")

st.success("Dashboard loaded successfully!")

logging.info("Dashboard loaded successfully")