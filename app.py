
import streamlit as st
import pandas as pd
import logging
from io import BytesIO
from pathlib import Path

import config
from auth import (
    show_authentication,
    show_change_password,
    show_user_profile,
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
# LOGIN CHECK
# --------------------------------------------------

if not st.session_state["authenticated"]:
    show_authentication()
    st.stop()


# --------------------------------------------------
# ADMIN CHECK
# --------------------------------------------------

current_username = st.session_state["username"]

is_admin = (
    current_username.strip().lower()
    == str(config.ADMIN_USERNAME).strip().lower()
    and str(config.ADMIN_USERNAME).strip() != ""
)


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
    current_username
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
        st.warning(
            f"Could not load {Path(file_path).name}: {error}"
        )
        return pd.DataFrame()


def show_dataframe(df):

    if df.empty:
        st.info("No data available yet.")

    else:
        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )


def create_excel_report():

    output = BytesIO()

    datasets = {
        "Fitness Apps": config.FITNESS_DATA,
        "Verified Research": config.VERIFIED_DATA,
        "Social Media": config.SOCIAL_DATA,
        "Scorecard": config.SCORECARD_DATA
    }

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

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
        st.caption(
            f"{file_path.name} is not available yet."
        )


# --------------------------------------------------
# LOAD PROJECT DATA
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
    f"Logged in as: **{current_username}**"
)

if is_admin:
    st.sidebar.success("Admin Access")

pages = [
    "Home",
    "Application Comparison",
    "Verified Research",
    "Social Media Research",
    "Competitor Scorecard",
    "SEO Analysis",
    "Data Validation",
    "Research Tracker",
    "User Profile",
    "Change Password",
    "Download Reports",
    "About Project"
]

# Admin page is only added for the configured admin username.
if is_admin:
    pages.insert(1, "Admin Dashboard")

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
# HOME
# --------------------------------------------------

if selected_page == "Home":

    st.title("💪 Fitness App Competitive Analysis")

    st.subheader(
        "Nike Training Club vs Freeletics"
    )

    st.success(
        f"Welcome, {current_username}!"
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

        if (
            not social_df.empty
            and "Status" in social_df.columns
        ):

            verified_accounts = (
                social_df["Status"]
                .astype(str)
                .str.lower()
                .eq("verified")
                .sum()
            )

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
# ADMIN DASHBOARD
# --------------------------------------------------

elif selected_page == "Admin Dashboard":

    # Additional access check
    if not is_admin:
        st.error("You are not authorized to access this page.")
        st.stop()

    st.title("🛡️ Admin Dashboard")

    st.write(
        "Manage and review registered account information."
    )

    users_file = config.DATA_DIR / "users.csv"

    if not users_file.exists():

        st.warning("No registered users found.")

    else:

        try:

            users_df = pd.read_csv(
                users_file,
                dtype=str
            ).fillna("")

            if "Username" not in users_df.columns:
                st.error("User data format is invalid.")
                st.stop()

            total_users = len(users_df)

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Total Registered Users",
                    total_users
                )

            with col2:
                st.metric(
                    "Admin Account",
                    current_username
                )

            st.divider()

            st.subheader("👥 Registered Users")

            # Display only safe account information.
            display_columns = ["Username"]

            if "Created_At" in users_df.columns:
                display_columns.append("Created_At")

            safe_users_df = users_df[display_columns].copy()

            safe_users_df.columns = [
                "Username"
                if column == "Username"
                else "Registration Date"
                for column in safe_users_df.columns
            ]

            show_dataframe(safe_users_df)

            if "Created_At" in users_df.columns:

                st.divider()

                st.subheader("📈 User Registration Statistics")

                dates = pd.to_datetime(
                    users_df["Created_At"],
                    errors="coerce"
                ).dropna()

                if not dates.empty:

                    registration_counts = (
                        dates.dt.date
                        .value_counts()
                        .sort_index()
                    )

                    registration_df = pd.DataFrame({
                        "Registration Date": registration_counts.index.astype(str),
                        "New Users": registration_counts.values
                    })

                    st.line_chart(
                        registration_df.set_index(
                            "Registration Date"
                        )
                    )

                else:
                    st.info(
                        "Registration date information is not available yet."
                    )

            st.divider()

            st.caption(
                "Password hashes and salts are intentionally hidden."
            )

        except Exception as error:

            st.error(
                f"Could not load user information: {error}"
            )


# --------------------------------------------------
# APPLICATION COMPARISON
# --------------------------------------------------

elif selected_page == "Application Comparison":

    st.title("📊 Application Comparison")

    show_dataframe(fitness_df)

    if (
        not fitness_df.empty
        and "Workout_Types" in fitness_df.columns
    ):

        comparison_data = []

        for _, row in fitness_df.iterrows():

            workout_text = str(row["Workout_Types"])

            workouts = [
                item.strip()
                for item in workout_text.split(";")
                if item.strip()
                and item.lower() != "nan"
            ]

            comparison_data.append({
                "App_Name": row.get(
                    "App_Name",
                    "Unknown"
                ),
                "Workout_Count": len(workouts)
            })

        chart_df = pd.DataFrame(comparison_data)

        if not chart_df.empty:

            st.subheader(
                "Workout Category Comparison"
            )

            st.bar_chart(
                chart_df.set_index("App_Name")
            )

        st.caption(
            "Counts represent listed categories, not workout quality."
        )


# --------------------------------------------------
# VERIFIED RESEARCH
# --------------------------------------------------

elif selected_page == "Verified Research":

    st.title("✅ Verified Research")

    show_dataframe(verified_df)

    if (
        not verified_df.empty
        and "Workout_Features" in verified_df.columns
    ):

        feature_data = []

        for _, row in verified_df.iterrows():

            features = [
                item.strip()
                for item in str(
                    row["Workout_Features"]
                ).split(";")
                if item.strip()
                and item.lower() != "nan"
            ]

            feature_data.append({
                "App_Name": row.get(
                    "App_Name",
                    "Unknown"
                ),
                "Feature_Count": len(features)
            })

        feature_df = pd.DataFrame(feature_data)

        if not feature_df.empty:

            st.subheader("Workout Feature Count")

            st.bar_chart(
                feature_df.set_index("App_Name")
            )


# --------------------------------------------------
# SOCIAL MEDIA RESEARCH
# --------------------------------------------------

elif selected_page == "Social Media Research":

    st.title("📱 Social Media Research")

    show_dataframe(social_df)

    if (
        not social_df.empty
        and "Status" in social_df.columns
    ):

        st.subheader("Research Status")

        status_counts = (
            social_df["Status"]
            .fillna("Pending")
            .value_counts()
        )

        st.bar_chart(status_counts)


# --------------------------------------------------
# COMPETITOR SCORECARD
# --------------------------------------------------

elif selected_page == "Competitor Scorecard":

    st.title("🏆 Competitor Scorecard")

    show_dataframe(scorecard_df)


# --------------------------------------------------
# SEO ANALYSIS
# --------------------------------------------------

elif selected_page == "SEO Analysis":

    st.title("🔎 SEO Analysis")

    show_dataframe(seo_df)


# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

elif selected_page == "Data Validation":

    st.title("🧪 Data Validation")

    show_dataframe(validation_df)


# --------------------------------------------------
# RESEARCH TRACKER
# --------------------------------------------------

elif selected_page == "Research Tracker":

    st.title("📝 Research Tracker")

    show_research_tracker()


# --------------------------------------------------
# USER PROFILE
# --------------------------------------------------

elif selected_page == "User Profile":

    show_user_profile()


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

    report_files = [
        config.REPORTS_DIR / "competitor_analysis.md",
        config.REPORTS_DIR / "final_competitor_analysis_report.md",
        config.REPORTS_DIR / "seo_analysis_results.csv",
        config.REPORTS_DIR / "verified_social_media_results.csv",
        config.REPORTS_DIR / "competitor_research_summary.csv",
        config.REPORTS_DIR / "data_validation_report.csv"
    ]

    st.subheader("Other Project Reports")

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

    st.write(
        "Project Version:",
        config.PROJECT_VERSION
    )

    st.write(
        "Project Author:",
        config.PROJECT_AUTHOR
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Fitness App Competitive Analysis | Python & Streamlit Project"
)
