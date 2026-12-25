
import streamlit as st
import pandas as pd
import logging
import matplotlib.pyplot as plt

from pathlib import Path
from io import BytesIO
import config

from research_tracker import show_research_tracker


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title=config.DASHBOARD_TITLE,
    page_icon=config.DASHBOARD_ICON,
    layout="wide"
)


# ==================================================
# LOGGING
# ==================================================

config.LOGS_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(config.LOGS_DIR / "dashboard.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("Main dashboard started")


# ==================================================
# LOAD CSV FUNCTION
# ==================================================

def load_csv(file_path):

    try:
        if Path(file_path).exists():
            return pd.read_csv(file_path)

        return pd.DataFrame()

    except Exception as error:
        logging.error(f"CSV loading error: {error}")
        return pd.DataFrame()


# ==================================================
# LOAD PROJECT DATA
# ==================================================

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


# ==================================================
# HELPER FUNCTIONS
# ==================================================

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


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("💪 Fitness Analytics")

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

st.sidebar.info(
    "Fitness App Competitive Analysis\n\n"
    "Nike Training Club vs Freeletics"
)


# ==================================================
# HOME PAGE
# ==================================================

if page == "Home":

    st.title("💪 Fitness App Competitive Analysis")

    st.write(
        "Welcome to the Fitness Application "
        "Competitive Analysis Dashboard."
    )

    st.caption(
        "Python | Pandas | Streamlit | Data Analytics"
    )

    st.divider()

    if fitness_df.empty:

        st.error("Fitness data not found.")
        st.stop()

    total_apps = len(fitness_df)

    if "Workout_Types" in fitness_df.columns:

        total_workouts = sum(
            get_workout_count(value)
            for value in fitness_df["Workout_Types"]
        )

    else:

        total_workouts = 0

    total_research = (
        len(verified_df)
        + len(social_df)
        + len(scorecard_df)
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Applications",
        total_apps
    )

    col2.metric(
        "Workout Categories Listed",
        total_workouts
    )

    col3.metric(
        "Research Records",
        total_research
    )

    st.divider()

    st.subheader("🔎 Search Applications")

    search_text = st.text_input(
        "Search by application name",
        placeholder="Nike or Freeletics"
    )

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

    st.dataframe(
        filtered_df,
        width="stretch",
        hide_index=True
    )

    st.divider()

    st.subheader("🏋️ Workout Category Comparison")

    if all(
        column in fitness_df.columns
        for column in ["App_Name", "Workout_Types"]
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

        st.caption(
            "Counts represent categories listed in the dataset, "
            "not workout quality."
        )

    st.success("Main dashboard loaded successfully!")


# ==================================================
# APPLICATION COMPARISON
# ==================================================

elif page == "Application Comparison":

    st.title("⚖️ Application Comparison")

    if fitness_df.empty:

        st.warning("Fitness data is unavailable.")

    else:

        st.dataframe(
            fitness_df,
            width="stretch",
            hide_index=True
        )

        required_columns = [
            "App_Name",
            "Subscription",
            "Workout_Types"
        ]

        if all(
            column in fitness_df.columns
            for column in required_columns
        ):

            comparison_df = fitness_df[
                required_columns
            ].copy()

            comparison_df["Workout Category Count"] = (
                comparison_df["Workout_Types"].apply(
                    get_workout_count
                )
            )

            st.subheader("Workout Comparison")

            st.bar_chart(
                comparison_df.set_index("App_Name")[
                    "Workout Category Count"
                ]
            )

            st.subheader("💡 Comparison Insights")

            for _, row in comparison_df.iterrows():

                st.write(
                    f"**{row['App_Name']}** has "
                    f"{row['Workout Category Count']} "
                    "listed workout categories."
                )

            if len(comparison_df) >= 2:

                first = comparison_df.iloc[0]
                second = comparison_df.iloc[1]

                if (
                    first["Workout Category Count"]
                    > second["Workout Category Count"]
                ):

                    st.info(
                        f"{first['App_Name']} has more listed "
                        "workout categories in this dataset."
                    )

                elif (
                    second["Workout Category Count"]
                    > first["Workout Category Count"]
                ):

                    st.info(
                        f"{second['App_Name']} has more listed "
                        "workout categories in this dataset."
                    )

                else:

                    st.info(
                        "Both applications have the same "
                        "number of listed categories."
                    )


# ==================================================
# VERIFIED RESEARCH
# ==================================================

elif page == "Verified Research":

    st.title("✅ Verified Research")

    if not verified_df.empty:

        st.dataframe(
            verified_df,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("Verified research data is unavailable.")


# ==================================================
# SOCIAL MEDIA RESEARCH
# ==================================================

elif page == "Social Media Research":

    st.title("📱 Social Media Research")

    if not social_df.empty:

        st.dataframe(
            social_df,
            width="stretch",
            hide_index=True
        )

        if "Status" in social_df.columns:

            st.subheader("Research Status")

            st.bar_chart(
                social_df["Status"]
                .fillna("Unknown")
                .value_counts()
            )

    else:

        st.info("Social media data is unavailable.")


# ==================================================
# COMPETITOR SCORECARD
# ==================================================

elif page == "Competitor Scorecard":

    st.title("📋 Competitor Scorecard")

    if not scorecard_df.empty:

        st.dataframe(
            scorecard_df,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("Competitor scorecard is unavailable.")


# ==================================================
# SEO ANALYSIS
# ==================================================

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


# ==================================================
# DATA VALIDATION
# ==================================================

elif page == "Data Validation":

    st.title("🧪 Data Validation Report")

    if not validation_df.empty:

        st.dataframe(
            validation_df,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("Data validation report is unavailable.")


# ==================================================
# RESEARCH TRACKER INTEGRATION
# ==================================================

elif page == "Research Tracker":

    st.title("🗂️ Research Tracking System")

    st.write(
        "Add and manage competitor research records "
        "without leaving the main dashboard."
    )

    show_research_tracker()


# ==================================================
# DOWNLOAD REPORTS
# ==================================================

elif page == "Download Reports":

    st.title("📥 Download Project Reports")

    # EXCEL REPORT

    st.subheader("📊 Excel Report")

    def create_excel_report():

        output = BytesIO()

        with pd.ExcelWriter(
            output,
            engine="openpyxl"
        ) as writer:

            fitness_df.to_excel(
                writer,
                sheet_name="Fitness Applications",
                index=False
            )

            if not verified_df.empty:

                verified_df.to_excel(
                    writer,
                    sheet_name="Verified Research",
                    index=False
                )

            if not social_df.empty:

                social_df.to_excel(
                    writer,
                    sheet_name="Social Media",
                    index=False
                )

            if not scorecard_df.empty:

                scorecard_df.to_excel(
                    writer,
                    sheet_name="Scorecard",
                    index=False
                )

            if not seo_df.empty:

                seo_df.to_excel(
                    writer,
                    sheet_name="SEO Analysis",
                    index=False
                )

            if not validation_df.empty:

                validation_df.to_excel(
                    writer,
                    sheet_name="Data Validation",
                    index=False
                )

        output.seek(0)

        return output.getvalue()

    try:

        excel_data = create_excel_report()

        st.download_button(
            "📥 Download Excel Report",
            data=excel_data,
            file_name="Fitness_App_Competitive_Analysis.xlsx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )

    except Exception as error:

        st.error(f"Excel error: {error}")
        logging.error(f"Excel error: {error}")

    st.divider()

    # PNG CHART DOWNLOAD

    st.subheader("📈 Workout Comparison Chart")

    if all(
        column in fitness_df.columns
        for column in ["App_Name", "Workout_Types"]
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

        ax.set_title(
            "Fitness Application Workout Comparison"
        )

        ax.set_xlabel("Applications")
        ax.set_ylabel("Workout Categories")
        ax.grid(axis="y", alpha=0.3)

        fig.tight_layout()

        image_buffer = BytesIO()

        fig.savefig(
            image_buffer,
            format="png",
            dpi=300,
            bbox_inches="tight"
        )

        plt.close(fig)

        image_buffer.seek(0)

        chart_image = image_buffer.getvalue()

        st.image(
            chart_image,
            width="stretch"
        )

        st.download_button(
            "📥 Download Chart as PNG",
            data=chart_image,
            file_name="fitness_workout_comparison.png",
            mime="image/png"
        )

    # PDF REPORT

    st.divider()

    st.subheader("📄 PDF Report")

    pdf_path = config.PDF_REPORT

    if pdf_path.exists():

        with open(pdf_path, "rb") as pdf_file:

            st.download_button(
                "📥 Download PDF Report",
                data=pdf_file,
                file_name="Fitness_App_Competitive_Analysis.pdf",
                mime="application/pdf"
            )

    else:

        st.warning(
            "PDF report is unavailable. "
            "Generate it using notebooks/create_pdf_report.py."
        )


# ==================================================
# ABOUT PROJECT
# ==================================================

elif page == "About Project":

    st.title("ℹ️ About Project")

    st.write(
        "**Project:** " + config.PROJECT_NAME
    )

    st.write(
        "**Version:** " + config.PROJECT_VERSION
    )

    st.write(
        "**Author:** " + config.PROJECT_AUTHOR
    )

    st.write("### Technologies Used")

    st.markdown(
        """
        - Python
        - Pandas
        - Streamlit
        - Matplotlib
        - Excel / OpenPyXL
        - CSV Data Analysis
        """
    )

    st.write("### Applications Compared")

    st.write("1. Nike Training Club")
    st.write("2. Freeletics")

    st.info(
        "This project compares publicly researched "
        "features and information. Research entries "
        "should be verified before drawing conclusions."
    )


# ==================================================
# FOOTER
# ==================================================

st.sidebar.divider()

st.sidebar.caption(
    "Fitness App Competitive Analysis | Version 1.0.0"
)

logging.info(f"Dashboard page opened: {page}")
