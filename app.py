
import streamlit as st
import pandas as pd
import logging
import config

# ==========================================
# 1. LOGGING CONFIGURATION
# ==========================================

config.LOGS_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=config.LOGS_DIR / "dashboard.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)

logger = logging.getLogger(__name__)

logger.info("Dashboard started")

# ==========================================
# 2. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title=config.DASHBOARD_TITLE,
    page_icon=config.DASHBOARD_ICON,
    layout="wide"
)

# ==========================================
# 3. PROJECT TITLE
# ==========================================

st.title("💪 Fitness App Competitive Analysis")

st.subheader(
    "A Comparative Study of Nike Training Club and Freeletics"
)

st.write(
    "An interactive dashboard for fitness application research "
    "and competitor analysis."
)

st.divider()

# ==========================================
# 4. DATA LOADING
# ==========================================

@st.cache_data
def load_csv(file_path):
    return pd.read_csv(file_path)


def load_data(file_path, name):

    try:

        if file_path.exists():

            df = load_csv(str(file_path))

            logger.info("%s loaded successfully", name)

            return df

        logger.warning("%s file not found", name)

        st.warning(f"{name} file not found.")

        return pd.DataFrame()

    except Exception:

        logger.exception("Unable to load %s", name)

        st.error(f"Error loading {name}")

        return pd.DataFrame()


# ==========================================
# 5. LOAD ALL DATA
# ==========================================

fitness_data = load_data(
    config.FITNESS_DATA,
    "Fitness Data"
)

verified_data = load_data(
    config.VERIFIED_DATA,
    "Verified Research"
)

social_data = load_data(
    config.SOCIAL_DATA,
    "Social Media Research"
)

scorecard_data = load_data(
    config.SCORECARD_DATA,
    "Competitor Scorecard"
)

seo_data = load_data(
    config.REPORTS_DIR / "seo_analysis_results.csv",
    "SEO Analysis"
)

validation_data = load_data(
    config.REPORTS_DIR / "data_validation_report.csv",
    "Data Validation Report"
)

# ==========================================
# 6. PROJECT OVERVIEW
# ==========================================

st.header("📊 Project Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Fitness Applications",
    len(fitness_data)
)

col2.metric(
    "Verified Research Records",
    len(verified_data)
)

col3.metric(
    "Competitor Records",
    len(scorecard_data)
)

st.divider()

# ==========================================
# 7. WORKOUT COMPARISON
# ==========================================

st.header("🏋️ Workout Feature Comparison")

if not verified_data.empty:

    if {"App_Name", "Workout_Features"}.issubset(
        verified_data.columns
    ):

        feature_counts = {}

        for _, row in verified_data.iterrows():

            features = str(
                row["Workout_Features"]
            ).split(";")

            feature_counts[row["App_Name"]] = len(
                [f for f in features if f.strip()]
            )

        chart_data = pd.DataFrame(
            list(feature_counts.items()),
            columns=["Application", "Feature Count"]
        )

        st.bar_chart(
            chart_data.set_index("Application")
        )

    else:

        st.warning("Workout feature columns are missing.")

else:

    st.info("Verified research data unavailable.")

st.divider()

# ==========================================
# 8. FITNESS APP DETAILS
# ==========================================

st.header("📱 Fitness Application Details")

if not fitness_data.empty:

    if "App_Name" in fitness_data.columns:

        app_names = fitness_data["App_Name"].dropna().tolist()

        if app_names:

            selected_app = st.selectbox(
                "Select Application",
                app_names
            )

            details = fitness_data[
                fitness_data["App_Name"] == selected_app
            ]

            st.dataframe(
                details,
                width="stretch"
            )

st.divider()

# ==========================================
# 9. SEO ANALYSIS
# ==========================================

st.header("🔍 SEO Analysis")

if not seo_data.empty:

    st.dataframe(
        seo_data,
        width="stretch"
    )

    st.download_button(
        "Download SEO Report",
        seo_data.to_csv(index=False),
        "seo_analysis.csv",
        "text/csv"
    )

else:

    st.info("SEO report unavailable.")

st.divider()

# ==========================================
# 10. SOCIAL MEDIA RESEARCH
# ==========================================

st.header("🌐 Social Media Research")

if not social_data.empty:

    st.dataframe(
        social_data,
        width="stretch"
    )

    st.download_button(
        "Download Social Media Data",
        social_data.to_csv(index=False),
        "social_media_research.csv",
        "text/csv"
    )

    if {"Company", "Status", "Platform"}.issubset(
        social_data.columns
    ):

        company_status = social_data.groupby(
            "Company"
        )["Status"].apply(
            lambda values: all(
                str(value).strip().lower() == "verified"
                for value in values
            )
        )

        if not company_status.empty and company_status.all():

            verified_social = social_data[
                social_data["Status"].astype(str).str.lower()
                == "verified"
            ]

            st.bar_chart(
                verified_social.groupby("Company")[
                    "Platform"
                ].count()
            )

        else:

            st.info(
                "Social media comparison is hidden because "
                "some account records are pending verification."
            )

st.divider()

# ==========================================
# 11. COMPETITOR SCORECARD
# ==========================================

st.header("📋 Competitor Scorecard")

if not scorecard_data.empty:

    st.dataframe(
        scorecard_data,
        width="stretch"
    )

    st.download_button(
        "Download Competitor Scorecard",
        scorecard_data.to_csv(index=False),
        "competitor_scorecard.csv",
        "text/csv"
    )

    if "Research_Status" in scorecard_data.columns:

        st.subheader("Research Status")

        st.bar_chart(
            scorecard_data["Research_Status"].value_counts()
        )

st.divider()

# ==========================================
# 12. STRENGTHS AND LIMITATIONS
# ==========================================

st.header("⚖️ Strengths and Limitations")

required = [
    "App_Name",
    "Area",
    "Strength",
    "Limitation"
]

if not scorecard_data.empty and all(
    column in scorecard_data.columns
    for column in required
):

    for app_name in scorecard_data["App_Name"].dropna().unique():

        with st.expander(app_name):

            app_rows = scorecard_data[
                scorecard_data["App_Name"] == app_name
            ]

            for _, row in app_rows.iterrows():

                st.markdown(f"### {row['Area']}")

                st.write("**Strength:**", row["Strength"])

                st.write("**Limitation:**", row["Limitation"])

st.divider()

# ==========================================
# 13. DATA VALIDATION REPORT
# ==========================================

st.header("✅ Data Validation Report")

if not validation_data.empty:

    st.dataframe(
        validation_data,
        width="stretch"
    )

    if "Status" in validation_data.columns:

        total_files = len(validation_data)

        passed = (
            validation_data["Status"] == "PASS"
        ).sum()

        failed = (
            validation_data["Status"] == "FAIL"
        ).sum()

        col1, col2, col3 = st.columns(3)

        col1.metric("Files Checked", total_files)

        col2.metric("Passed", int(passed))

        col3.metric("Failed", int(failed))

    st.download_button(
        "Download Validation Report",
        validation_data.to_csv(index=False),
        "data_validation_report.csv",
        "text/csv"
    )

else:

    st.warning(
        "Validation report not found. "
        "Run notebooks/data_validation.py first."
    )

st.divider()

# ==========================================
# 14. VERIFIED RESEARCH
# ==========================================

st.header("📚 Verified Research")

if not verified_data.empty:

    st.dataframe(
        verified_data,
        width="stretch"
    )

    st.download_button(
        "Download Verified Research",
        verified_data.to_csv(index=False),
        "verified_research.csv",
        "text/csv"
    )

st.divider()

# ==========================================
# 15. PDF REPORT
# ==========================================

st.header("📄 Project PDF Report")

if config.PDF_REPORT.exists():

    with open(config.PDF_REPORT, "rb") as pdf:

        st.download_button(
            "Download PDF Report",
            pdf,
            "Fitness_App_Competitive_Analysis.pdf",
            "application/pdf"
        )

else:

    st.info("PDF report has not been generated yet.")

st.divider()

# ==========================================
# 16. PROJECT INFORMATION
# ==========================================

st.header("ℹ️ Project Information")

st.write("Project:", config.PROJECT_NAME)

st.write("Version:", config.PROJECT_VERSION)

st.write("Author:", config.PROJECT_AUTHOR)

st.caption(
    "Developed for academic and educational purposes."
)

logger.info("Dashboard completed successfully")
