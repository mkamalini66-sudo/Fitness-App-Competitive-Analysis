
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import logging
from io import BytesIO
from pathlib import Path

import config
from auth import (
    show_authentication,
    show_change_password,
    logout_user
)
from research_tracker import show_research_tracker


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Fitness App Competitive Analysis",
    page_icon="💪",
    layout="wide"
)

# --------------------------------------------------
# SESSION MANAGEMENT
# --------------------------------------------------

if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if "username" not in st.session_state:
    st.session_state["username"] = ""


# --------------------------------------------------
# LOGIN PAGE
# --------------------------------------------------

if not st.session_state["authenticated"]:
    show_authentication()
    st.stop()


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

config.LOGS_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(config.LOGS_DIR / "dashboard.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info(
    "Dashboard accessed by %s",
    st.session_state["username"]
)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def load_csv(file_path):
    try:
        if Path(file_path).exists():
            return pd.read_csv(file_path)
        return pd.DataFrame()
    except Exception as error:
        st.warning(f"Could not load {Path(file_path).name}: {error}")
        return pd.DataFrame()


def create_excel_report():
    output = BytesIO()

    datasets = {
        "Fitness Apps": config.FITNESS_DATA,
        "Verified Research": config.VERIFIED_DATA,
        "Social Media": config.SOCIAL_DATA,
        "Scorecard": config.SCORECARD_DATA
    }

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for sheet_name, file_path in datasets.items():
            df = load_csv(file_path)

            if df.empty:
                df = pd.DataFrame({
                    "Information": ["No data available"]
                })

            df.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False
            )

    output.seek(0)
    return output


def show_dataframe(df):
    if df.empty:
        st.info("No data available yet.")
    else:
        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )


def show_download_button(file_path, label):
    file_path = Path(file_path)

    if file_path.exists():
        with open(file_path, "rb") as file:
            st.download_button(
                label=label,
                data=file.read(),
                file_name=file_path.name,
                key=f"download_{file_path.name}"
            )
    else:
        st.caption(f"{file_path.name} is not available yet.")


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

fitness_df = load_csv(config.FITNESS_DATA)
verified_df = load_csv(config.VERIFIED_DATA)
social_df = load_csv(config.SOCIAL_DATA)
scorecard_df = load_csv(config.SCORECARD_DATA)

seo_df = load_csv(
    config.REPORTS_DIR / "seo_analysis_results.csv"
)

validation_df = load_csv(
    config.REPORTS_DIR / "data_validation_report.csv"
)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("💪 Fitness Analysis")

st.sidebar.write(
    f"Logged in as: **{st.session_state['username']}**"
)

pages = [
    "Home",
    "Application Comparison",
    "Verified Research",
    "Social Media Research",
    "Competitor Scorecard",
    "SEO Analysis",
    "Data Validation",
    "Research Tracker",
    "Change Password",
    "Download Reports",
    "About Project"
]

selected_page = st.sidebar.radio(
    "Navigate",
    pages
)

st.sidebar.divider()

if st.sidebar.button(
    "🚪 Logout",
    width="stretch"
):
    logout_user()


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

if selected_page == "Home":

    st.title("💪 Fitness App Competitive Analysis")
    st.subheader("Nike Training Club vs Freeletics")

    st.write(
        "A comparative study of two popular fitness applications."
    )

    st.success(
        f"Welcome, {st.session_state['username']}!"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Applications",
            len(fitness_df)
        )

    with col2:
        st.metric(
            "Verified Research Records",
            len(verified_df)
        )

    with col3:
        verified_accounts = 0

        if not social_df.empty and "Status" in social_df.columns:
            verified_accounts = (
                social_df["Status"].astype(str).str.lower() == "verified"
            ).sum()

        st.metric(
            "Verified Social Records",
            int(verified_accounts)
        )

    st.divider()

    st.subheader("Application Dataset")
    show_dataframe(fitness_df)

    st.subheader("Project Overview")

    st.markdown("""
    - Compare fitness application features.
    - Study workout categories.
    - Review official research sources.
    - Analyze social media presence.
    - Track competitor research progress.
    - Download project reports.
    """)


# --------------------------------------------------
# APPLICATION COMPARISON
# --------------------------------------------------

elif selected_page == "Application Comparison":

    st.title("📊 Application Comparison")

    show_dataframe(fitness_df)

    if not fitness_df.empty:

        st.subheader("Workout Category Comparison")

        if "Workout_Types" in fitness_df.columns:

            comparison_data = []

            for _, row in fitness_df.iterrows():
                workout_text = str(row["Workout_Types"])

                if workout_text.strip() and workout_text.lower() != "nan":
                    workouts = [
                        item.strip()
                        for item in workout_text.split(";")
                        if item.strip()
                    ]
                else:
                    workouts = []

                comparison_data.append({
                    "App_Name": row.get("App_Name", "Unknown"),
                    "Workout_Count": len(workouts)
                })

            chart_df = pd.DataFrame(comparison_data)

            if not chart_df.empty:
                st.bar_chart(
                    chart_df.set_index("App_Name")
                )

                st.caption(
                    "Counts represent listed workout categories, "
                    "not workout quality or effectiveness."
                )

        else:
            st.warning("Workout_Types column is missing.")


# --------------------------------------------------
# VERIFIED RESEARCH
# --------------------------------------------------

elif selected_page == "Verified Research":

    st.title("✅ Verified Research")

    show_dataframe(verified_df)

    if not verified_df.empty and "Workout_Features" in verified_df.columns:

        st.subheader("Workout Feature Count")

        feature_data = []

        for _, row in verified_df.iterrows():

            feature_text = str(row["Workout_Features"])

            features = [
                item.strip()
                for item in feature_text.split(";")
                if item.strip() and item.lower() != "nan"
            ]

            feature_data.append({
                "App_Name": row.get("App_Name", "Unknown"),
                "Feature_Count": len(features)
            })

        feature_df = pd.DataFrame(feature_data)

        if not feature_df.empty:
            st.bar_chart(
                feature_df.set_index("App_Name")
            )

        st.caption(
            "Feature counts are based on the categories recorded "
            "in the research CSV."
        )


# --------------------------------------------------
# SOCIAL MEDIA RESEARCH
# --------------------------------------------------

elif selected_page == "Social Media Research":

    st.title("📱 Social Media Research")

    show_dataframe(social_df)

    if not social_df.empty and "Status" in social_df.columns:

        st.subheader("Research Status")

        status_counts = (
            social_df["Status"]
            .fillna("Pending")
            .value_counts()
        )

        st.bar_chart(status_counts)

        st.info(
            "Only records marked Verified are counted as verified. "
            "Pending records still require research."
        )


# --------------------------------------------------
# COMPETITOR SCORECARD
# --------------------------------------------------

elif selected_page == "Competitor Scorecard":

    st.title("🏆 Competitor Scorecard")

    show_dataframe(scorecard_df)

    st.write(
        "Use this page to review the collected competitor "
        "research and identify missing information."
    )


# --------------------------------------------------
# SEO ANALYSIS
# --------------------------------------------------

elif selected_page == "SEO Analysis":

    st.title("🔎 SEO Analysis")

    show_dataframe(seo_df)

    if seo_df.empty:
        st.warning(
            "SEO results are not available. Run "
            "notebooks/seo_analysis.py first."
        )


# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

elif selected_page == "Data Validation":

    st.title("🧪 Data Validation")

    show_dataframe(validation_df)

    if validation_df.empty:
        st.warning(
            "Validation report is not available. Run "
            "notebooks/data_validation.py first."
        )


# --------------------------------------------------
# RESEARCH TRACKER
# --------------------------------------------------

elif selected_page == "Research Tracker":

    st.title("📝 Research Tracker")

    show_research_tracker()


# --------------------------------------------------
# CHANGE PASSWORD
# --------------------------------------------------

elif selected_page == "Change Password":

    show_change_password()


# --------------------------------------------------
# DOWNLOAD REPORTS
# --------------------------------------------------

elif selected_page == "Download Reports":

    st.title("📥 Download Project Reports")

    st.subheader("Excel Report")

    excel_file = create_excel_report()

    st.download_button(
        label="Download Complete Excel Report",
        data=excel_file,
        file_name="Fitness_App_Competitive_Analysis.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    st.divider()

    st.subheader("PDF Report")

    show_download_button(
        config.PDF_REPORT,
        "Download PDF Report"
    )

    st.divider()

    st.subheader("Other Project Reports")

    report_files = [
        config.REPORTS_DIR / "competitor_analysis.md",
        config.REPORTS_DIR / "final_competitor_analysis_report.md",
        config.REPORTS_DIR / "seo_analysis_results.csv",
        config.REPORTS_DIR / "verified_social_media_results.csv",
        config.REPORTS_DIR / "competitor_research_summary.csv",
        config.REPORTS_DIR / "data_validation_report.csv"
    ]

    for report_file in report_files:
        show_download_button(
            report_file,
            f"Download {report_file.name}"
        )

    st.divider()

    st.subheader("Project Charts")

    image_files = [
        config.IMAGES_DIR / "fitness_comparison.png",
        config.IMAGES_DIR / "verified_workout_comparison.png",
        config.IMAGES_DIR / "verified_social_media.png",
        config.IMAGES_DIR / "competitor_research_status.png",
        config.IMAGES_DIR / "workout_feature_comparison.png"
    ]

    for image_file in image_files:
        show_download_button(
            image_file,
            f"Download {image_file.name}"
        )


# --------------------------------------------------
# ABOUT PROJECT
# --------------------------------------------------

elif selected_page == "About Project":

    st.title("ℹ️ About Project")

    st.subheader(
        "Digital Competitive Analysis of Fitness Applications"
    )

    st.write(
        "A comparative study of Nike Training Club and Freeletics."
    )

    st.markdown("""
    **Technologies Used**

    - Python
    - Streamlit
    - Pandas
    - Matplotlib
    - CSV
    - Git and GitHub

    **Main Objectives**

    1. Compare application features.
    2. Study workout categories.
    3. Analyze social media presence.
    4. Review SEO information.
    5. Track competitor research.
    6. Generate downloadable reports.
    """)

    st.write("Project Version:", config.PROJECT_VERSION)
    st.write("Project Author:", config.PROJECT_AUTHOR)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Fitness App Competitive Analysis | Python & Streamlit Project"
)
