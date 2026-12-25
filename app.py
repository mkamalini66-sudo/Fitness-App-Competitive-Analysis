
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import logging

from pathlib import Path
from io import BytesIO

import config
from auth import show_authentication, logout_user
from research_tracker import show_research_tracker


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Fitness Analytics",
    page_icon="💪",
    layout="wide"
)


# ==========================================
# LOGGING
# ==========================================

config.LOGS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

logging.basicConfig(
    filename=str(config.LOGS_DIR / "dashboard.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ==========================================
# SESSION INITIALIZATION
# ==========================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "username" not in st.session_state:
    st.session_state.username = ""


# ==========================================
# LOGIN PROTECTION
# ==========================================

if not st.session_state.authenticated:

    show_authentication()

    st.stop()


# ==========================================
# LOAD DATA
# ==========================================

def load_csv(file_path):

    try:

        if Path(file_path).exists():
            return pd.read_csv(file_path)

        return pd.DataFrame()

    except Exception as error:

        logging.error(f"Data loading error: {error}")

        return pd.DataFrame()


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


# ==========================================
# HELPER FUNCTIONS
# ==========================================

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


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("💪 Fitness Analytics")

st.sidebar.success(
    f"Logged in as: {st.session_state.username}"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Application Comparison",
        "Verified Research",
        "Social Media Research",
        "Competitor Scorecard",
        "SEO Analysis",
        "Data Validation",
        "Research Tracker",
        "Download Reports",
        "About Project"
    ]
)

st.sidebar.divider()

if st.sidebar.button(
    "🚪 Logout",
    use_container_width=True
):

    logging.info(
        f"User logged out: {st.session_state.username}"
    )

    logout_user()


# ==========================================
# HOME
# ==========================================

if page == "Home":

    st.title("💪 Fitness App Competitive Analysis")

    st.write(
        "Welcome to your Fitness Analytics Dashboard!"
    )

    st.caption(
        "Nike Training Club vs Freeletics"
    )

    st.divider()

    if fitness_df.empty:

        st.error("Fitness application data not found.")

        st.stop()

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

    col2.metric(
        "Workout Categories Listed",
        total_workouts
    )

    col3.metric(
        "Logged In User",
        st.session_state.username
    )

    st.divider()

    st.subheader("🔎 Search Applications")

    search = st.text_input(
        "Search application",
        placeholder="Nike or Freeletics"
    )

    filtered_df = fitness_df.copy()

    if search:

        mask = filtered_df.astype(str).apply(
            lambda column: column.str.contains(
                search,
                case=False,
                na=False
            )
        ).any(axis=1)

        filtered_df = filtered_df[mask]

    st.dataframe(
        filtered_df,
        width="stretch",
        hide_index=True
    )

    st.divider()

    st.subheader("🏋️ Workout Comparison")

    if all(
        col in fitness_df.columns
        for col in ["App_Name", "Workout_Types"]
    ):

        chart_data = pd.DataFrame({
            "Application": fitness_df["App_Name"],
            "Workout Categories": fitness_df[
                "Workout_Types"
            ].apply(get_workout_count)
        })

        st.bar_chart(
            chart_data.set_index("Application")
        )


# ==========================================
# APPLICATION COMPARISON
# ==========================================

elif page == "Application Comparison":

    st.title("⚖️ Application Comparison")

    if fitness_df.empty:

        st.warning("No application data available.")

    else:

        st.dataframe(
            fitness_df,
            width="stretch",
            hide_index=True
        )

        required = [
            "App_Name",
            "Subscription",
            "Workout_Types"
        ]

        if all(col in fitness_df.columns for col in required):

            comparison = fitness_df[required].copy()

            comparison["Workout Count"] = (
                comparison["Workout_Types"].apply(
                    get_workout_count
                )
            )

            st.subheader("Workout Category Comparison")

            st.bar_chart(
                comparison.set_index("App_Name")[
                    "Workout Count"
                ]
            )

            st.subheader("💡 Insights")

            for _, row in comparison.iterrows():

                st.write(
                    f"**{row['App_Name']}**: "
                    f"{row['Workout Count']} listed categories"
                )

            if len(comparison) >= 2:

                first = comparison.iloc[0]
                second = comparison.iloc[1]

                if first["Workout Count"] > second["Workout Count"]:

                    st.info(
                        f"{first['App_Name']} has more listed "
                        "categories in this dataset."
                    )

                elif first["Workout Count"] < second["Workout Count"]:

                    st.info(
                        f"{second['App_Name']} has more listed "
                        "categories in this dataset."
                    )

                else:

                    st.info(
                        "Both apps have the same category count."
                    )


# ==========================================
# VERIFIED RESEARCH
# ==========================================

elif page == "Verified Research":

    st.title("✅ Verified Research")

    if not verified_df.empty:

        st.dataframe(
            verified_df,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("No verified research data available.")


# ==========================================
# SOCIAL MEDIA
# ==========================================

elif page == "Social Media Research":

    st.title("📱 Social Media Research")

    if not social_df.empty:

        st.dataframe(
            social_df,
            width="stretch",
            hide_index=True
        )

        if "Status" in social_df.columns:

            st.bar_chart(
                social_df["Status"]
                .fillna("Unknown")
                .value_counts()
            )

    else:

        st.info("No social media data available.")


# ==========================================
# COMPETITOR SCORECARD
# ==========================================

elif page == "Competitor Scorecard":

    st.title("📋 Competitor Scorecard")

    if not scorecard_df.empty:

        st.dataframe(
            scorecard_df,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("No scorecard data available.")


# ==========================================
# SEO ANALYSIS
# ==========================================

elif page == "SEO Analysis":

    st.title("🌐 SEO Analysis")

    if not seo_df.empty:

        st.dataframe(
            seo_df,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("SEO report is unavailable.")


# ==========================================
# DATA VALIDATION
# ==========================================

elif page == "Data Validation":

    st.title("🧪 Data Validation")

    if not validation_df.empty:

        st.dataframe(
            validation_df,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("Validation report is unavailable.")


# ==========================================
# RESEARCH TRACKER
# ==========================================

elif page == "Research Tracker":

    st.title("🗂️ Research Tracking System")

    show_research_tracker()


# ==========================================
# DOWNLOAD REPORTS
# ==========================================

elif page == "Download Reports":

    st.title("📥 Download Reports")

    # EXCEL DOWNLOAD

    st.subheader("📊 Excel Report")

    def create_excel():

        output = BytesIO()

        with pd.ExcelWriter(
            output,
            engine="openpyxl"
        ) as writer:

            datasets = {
                "Fitness Applications": fitness_df,
                "Verified Research": verified_df,
                "Social Media": social_df,
                "Scorecard": scorecard_df,
                "SEO Analysis": seo_df,
                "Data Validation": validation_df
            }

            for sheet_name, dataframe in datasets.items():

                if not dataframe.empty:

                    dataframe.to_excel(
                        writer,
                        sheet_name=sheet_name,
                        index=False
                    )

        output.seek(0)

        return output.getvalue()

    try:

        excel_data = create_excel()

        st.download_button(
            "📥 Download Excel",
            data=excel_data,
            file_name="Fitness_Analysis.xlsx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )

    except Exception as error:

        st.error(f"Excel error: {error}")

    st.divider()

    # PNG CHART

    st.subheader("📈 Download Chart")

    if all(
        col in fitness_df.columns
        for col in ["App_Name", "Workout_Types"]
    ):

        chart_data = pd.DataFrame({
            "Application": fitness_df["App_Name"],
            "Workout Categories": fitness_df[
                "Workout_Types"
            ].apply(get_workout_count)
        })

        fig, ax = plt.subplots(figsize=(8, 5))

        ax.bar(
            chart_data["Application"],
            chart_data["Workout Categories"]
        )

        ax.set_title("Workout Category Comparison")

        ax.set_xlabel("Applications")

        ax.set_ylabel("Workout Categories")

        fig.tight_layout()

        buffer = BytesIO()

        fig.savefig(
            buffer,
            format="png",
            dpi=300
        )

        plt.close(fig)

        buffer.seek(0)

        chart_image = buffer.getvalue()

        st.image(
            chart_image,
            width="stretch"
        )

        st.download_button(
            "📥 Download PNG Chart",
            data=chart_image,
            file_name="Fitness_Comparison.png",
            mime="image/png"
        )

    st.divider()

    # PDF DOWNLOAD

    st.subheader("📄 PDF Report")

    pdf_path = config.PDF_REPORT

    if pdf_path.exists():

        with open(pdf_path, "rb") as pdf_file:

            st.download_button(
                "📥 Download PDF",
                data=pdf_file,
                file_name="Fitness_Analysis.pdf",
                mime="application/pdf"
            )

    else:

        st.warning("PDF report is unavailable.")


# ==========================================
# ABOUT PROJECT
# ==========================================

elif page == "About Project":

    st.title("ℹ️ About Project")

    st.write(f"Project: {config.PROJECT_NAME}")

    st.write(f"Version: {config.PROJECT_VERSION}")

    st.write(f"Author: {config.PROJECT_AUTHOR}")

    st.subheader("Technologies Used")

    st.markdown(
        """
        - Python
        - Pandas
        - Streamlit
        - Matplotlib
        - OpenPyXL
        - CSV Data Analysis
        """
    )

    st.subheader("Applications Compared")

    st.write("1. Nike Training Club")
    st.write("2. Freeletics")


# ==========================================
# FOOTER
# ==========================================

st.sidebar.divider()

st.sidebar.caption(
    "Fitness App Competitive Analysis"
)

logging.info(
    f"Dashboard opened by {st.session_state.username}: {page}"
)
