
import streamlit as st
import pandas as pd
import logging

from pathlib import Path
from io import BytesIO

import config

from auth import (
    show_authentication,
    show_change_password,
    show_user_profile,
    show_admin_dashboard,
    get_user_role,
    logout_user
)

from research_tracker import show_research_tracker

from activity_tracker import (
    log_activity,
    show_activity_history,
    show_admin_activity_history
)

from notifications import (
    show_notification_center,
    show_admin_notification_panel
)

from analytics import show_dashboard_analytics


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Fitness App Competitive Analysis",
    page_icon="💪",
    layout="wide"
)


# ==================================================
# LOGGING CONFIGURATION
# ==================================================

config.LOGS_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(config.LOGS_DIR / "dashboard.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ==================================================
# CREATE PROJECT DIRECTORIES
# ==================================================

config.DATA_DIR.mkdir(parents=True, exist_ok=True)
config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
config.IMAGES_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def load_csv(file_path):

    path = Path(file_path)

    if not path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(path)

    except (
        pd.errors.EmptyDataError,
        pd.errors.ParserError
    ):
        return pd.DataFrame()

    except Exception as error:

        logging.exception(
            "CSV loading error: %s",
            error
        )

        return pd.DataFrame()


def show_dataframe(df):

    if df is None or df.empty:

        st.info("No data available.")

    else:

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


def show_csv_page(
    title,
    file_path,
    description=""
):

    st.title(title)

    if description:
        st.write(description)

    df = load_csv(file_path)

    if df.empty:

        st.warning(
            "No data available. Run the related analysis script."
        )

        return

    show_dataframe(df)

    st.download_button(
        label="Download CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=Path(file_path).name,
        mime="text/csv"
    )


def show_download_button(file_path, label):

    path = Path(file_path)

    if path.exists():

        with open(path, "rb") as file:

            file_data = file.read()

        st.download_button(
            label=label,
            data=file_data,
            file_name=path.name,
            mime="application/octet-stream",
            key=f"download_{path.name}"
        )

    else:

        st.warning(
            f"File not found: {path.name}"
        )


def create_excel_report():

    output = BytesIO()

    datasets = {

        "Fitness Apps":
            config.FITNESS_DATA,

        "Verified Research":
            config.VERIFIED_DATA,

        "Social Media":
            config.SOCIAL_DATA,

        "Competitor Scorecard":
            config.SCORECARD_DATA,

        "Research Tracker":
            config.DATA_DIR / "research_tracker.csv",

        "Activity Logs":
            config.DATA_DIR / "activity_logs.csv",

        "Notifications":
            config.DATA_DIR / "notifications.csv",

        "Users":
            config.DATA_DIR / "users.csv"

    }

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        for sheet_name, file_path in datasets.items():

            df = load_csv(file_path)

            if df.empty:

                df = pd.DataFrame({
                    "Information": [
                        "No data available"
                    ]
                })

            # Do not export password hashes or salts.
            if sheet_name == "Users":

                df = df.drop(
                    columns=[
                        "Salt",
                        "Password_Hash"
                    ],
                    errors="ignore"
                )

            df.to_excel(
                writer,
                sheet_name=sheet_name[:31],
                index=False
            )

    output.seek(0)

    return output


# ==================================================
# AUTHENTICATION
# ==================================================

if not st.session_state.get(
    "authenticated",
    False
):

    show_authentication()
    st.stop()


username = st.session_state.get(
    "username",
    ""
)

if not username:

    st.error(
        "User session not found. Please login again."
    )

    st.stop()


user_role = get_user_role(username)


# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.title(
    "💪 Fitness Analysis"
)

st.sidebar.write(
    f"Welcome, **{username}**"
)

st.sidebar.caption(
    f"Role: {user_role}"
)

st.sidebar.divider()


# ==================================================
# USER NAVIGATION
# ==================================================

user_pages = [

    "Home",

    "Application Comparison",

    "Verified Research",

    "Social Media Research",

    "Competitor Scorecard",

    "SEO Analysis",

    "Data Validation",

    "Research Tracker",

    "Notification Center",

    "User Profile",

    "Change Password",

    "My Activity History",

    "Download Reports",

    "About Project"

]


# ==================================================
# ADMIN NAVIGATION
# ==================================================

admin_pages = [

    "Admin Dashboard",

    "All User Activity Logs",

    "Admin Notification Panel",

    "Dashboard Analytics"

]


if user_role == "Admin":

    pages = user_pages + admin_pages

else:

    pages = user_pages


selected_page = st.sidebar.radio(
    "Navigation",
    pages
)


# ==================================================
# LOGOUT
# ==================================================

st.sidebar.divider()

if st.sidebar.button(
    "🚪 Logout",
    use_container_width=True
):

    logout_user()
    st.rerun()


# ==================================================
# ACTIVITY TRACKING
# ==================================================

if st.session_state.get(
    "last_logged_page"
) != selected_page:

    log_activity(
        username,
        "Viewed Page",
        selected_page
    )

    st.session_state[
        "last_logged_page"
    ] = selected_page

    logging.info(
        "%s opened %s",
        username,
        selected_page
    )


# ==================================================
# HOME
# ==================================================

if selected_page == "Home":

    st.title(
        "💪 Fitness App Competitive Analysis"
    )

    st.subheader(
        "A Comparative Study of Nike Training Club and Freeletics"
    )

    st.write(
        """
        This project compares two fitness applications
        based on workout features, subscription models,
        social media presence and competitive position.
        """
    )

    fitness_df = load_csv(
        config.FITNESS_DATA
    )

    verified_df = load_csv(
        config.VERIFIED_DATA
    )

    social_df = load_csv(
        config.SOCIAL_DATA
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Fitness Applications",
        len(fitness_df)
    )

    col2.metric(
        "Verified Research Records",
        len(verified_df)
    )

    col3.metric(
        "Social Media Records",
        len(social_df)
    )

    st.divider()

    st.subheader(
        "Applications Under Study"
    )

    if not fitness_df.empty:

        for _, app in fitness_df.iterrows():

            with st.container(border=True):

                st.subheader(
                    str(app.get("App_Name", "Unknown"))
                )

                st.write(
                    "Category:",
                    app.get("Category", "N/A")
                )

                st.write(
                    "Subscription:",
                    app.get("Subscription", "N/A")
                )

                website = app.get("Website", "")

                if (
                    pd.notna(website)
                    and str(website).startswith("http")
                ):

                    st.markdown(
                        f"[Visit Official Website]({website})"
                    )

    st.divider()

    st.subheader(
        "Project Objectives"
    )

    st.write(
        """
        1. Compare fitness application features.
        2. Study subscription models.
        3. Analyze workout categories.
        4. Research social media presence.
        5. Identify competitor strengths and weaknesses.
        6. Present findings using an interactive dashboard.
        """
    )


# ==================================================
# APPLICATION COMPARISON
# ==================================================

elif selected_page == "Application Comparison":

    st.title(
        "📊 Application Comparison"
    )

    df = load_csv(
        config.FITNESS_DATA
    )

    show_dataframe(df)

    if (
        not df.empty
        and "Workout_Types" in df.columns
        and "App_Name" in df.columns
    ):

        st.subheader(
            "Workout Type Comparison"
        )

        comparison = []

        for _, row in df.iterrows():

            workout_types = str(
                row["Workout_Types"]
            ).split(";")

            comparison.append({

                "App_Name": row["App_Name"],

                "Workout_Count": len([
                    item
                    for item in workout_types
                    if item.strip()
                ])

            })

        comparison_df = pd.DataFrame(
            comparison
        )

        st.bar_chart(
            comparison_df.set_index(
                "App_Name"
            )
        )

        show_dataframe(
            comparison_df
        )


# ==================================================
# VERIFIED RESEARCH
# ==================================================

elif selected_page == "Verified Research":

    show_csv_page(
        "✅ Verified Research",
        config.VERIFIED_DATA,
        "Research information collected from official sources."
    )

    image_path = (
        config.IMAGES_DIR
        / "verified_workout_comparison.png"
    )

    if image_path.exists():

        st.subheader(
            "Verified Workout Comparison"
        )

        st.image(
            str(image_path),
            use_container_width=True
        )


# ==================================================
# SOCIAL MEDIA RESEARCH
# ==================================================

elif selected_page == "Social Media Research":

    show_csv_page(
        "📱 Social Media Research",
        config.SOCIAL_DATA,
        "Social media accounts and verification status."
    )

    image_path = (
        config.IMAGES_DIR
        / "verified_social_media.png"
    )

    if image_path.exists():

        st.subheader(
            "Social Media Analysis"
        )

        st.image(
            str(image_path),
            use_container_width=True
        )


# ==================================================
# COMPETITOR SCORECARD
# ==================================================

elif selected_page == "Competitor Scorecard":

    show_csv_page(
        "🏆 Competitor Scorecard",
        config.SCORECARD_DATA,
        "Comparison of competitor research status."
    )

    image_path = (
        config.IMAGES_DIR
        / "competitor_scorecard.png"
    )

    if image_path.exists():

        st.subheader(
            "Competitor Scorecard Chart"
        )

        st.image(
            str(image_path),
            use_container_width=True
        )


# ==================================================
# SEO ANALYSIS
# ==================================================

elif selected_page == "SEO Analysis":

    seo_file = (
        config.REPORTS_DIR
        / "seo_analysis_results.csv"
    )

    show_csv_page(
        "🔍 SEO Analysis",
        seo_file,
        "Website SEO information collected by the analysis script."
    )


# ==================================================
# DATA VALIDATION
# ==================================================

elif selected_page == "Data Validation":

    validation_file = (
        config.REPORTS_DIR
        / "data_validation_report.csv"
    )

    show_csv_page(
        "🛡️ Data Validation",
        validation_file,
        "Validation results for project datasets."
    )


# ==================================================
# RESEARCH TRACKER
# ==================================================

elif selected_page == "Research Tracker":

    st.title(
        "📋 Research Tracker"
    )

    show_research_tracker()


# ==================================================
# NOTIFICATION CENTER
# ==================================================

elif selected_page == "Notification Center":

    show_notification_center(
        username
    )


# ==================================================
# ADMIN NOTIFICATION PANEL
# ==================================================

elif selected_page == "Admin Notification Panel":

    if get_user_role(username) != "Admin":

        st.error(
            "Access denied. Admin only."
        )

    else:

        show_admin_notification_panel()


# ==================================================
# USER PROFILE
# ==================================================

elif selected_page == "User Profile":

    st.title(
        "👤 User Profile"
    )

    show_user_profile()


# ==================================================
# CHANGE PASSWORD
# ==================================================

elif selected_page == "Change Password":

    st.title(
        "🔐 Change Password"
    )

    show_change_password()


# ==================================================
# MY ACTIVITY HISTORY
# ==================================================

elif selected_page == "My Activity History":

    st.title(
        "📜 My Activity History"
    )

    show_activity_history()


# ==================================================
# ADMIN DASHBOARD
# ==================================================

elif selected_page == "Admin Dashboard":

    if get_user_role(username) != "Admin":

        st.error(
            "Access denied. Admin only."
        )

    else:

        show_admin_dashboard()


# ==================================================
# ALL USER ACTIVITY LOGS
# ==================================================

elif selected_page == "All User Activity Logs":

    if get_user_role(username) != "Admin":

        st.error(
            "Access denied. Admin only."
        )

    else:

        show_admin_activity_history()


# ==================================================
# DAY 89 - DASHBOARD ANALYTICS
# ==================================================

elif selected_page == "Dashboard Analytics":

    if get_user_role(username) != "Admin":

        st.error(
            "Access denied. Admin only."
        )

    else:

        show_dashboard_analytics()


# ==================================================
# DOWNLOAD REPORTS
# ==================================================

elif selected_page == "Download Reports":

    st.title(
        "📥 Download Project Reports"
    )

    st.write(
        "Download project datasets and generated reports."
    )

    st.subheader(
        "Complete Excel Report"
    )

    excel_file = create_excel_report()

    st.download_button(
        label="Download Complete Excel Report",
        data=excel_file,
        file_name="Fitness_App_Complete_Report.xlsx",
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    st.divider()

    st.subheader(
        "Individual Reports"
    )

    report_files = [

        config.PDF_REPORT,

        config.REPORTS_DIR
        / "competitor_analysis.md",

        config.REPORTS_DIR
        / "final_competitor_analysis_report.md",

        config.REPORTS_DIR
        / "seo_analysis_results.csv",

        config.REPORTS_DIR
        / "verified_social_media_results.csv",

        config.REPORTS_DIR
        / "competitor_research_summary.csv",

        config.REPORTS_DIR
        / "data_validation_report.csv"

    ]

    for report_file in report_files:

        report_path = Path(
            report_file
        )

        if report_path.exists():

            show_download_button(
                report_path,
                f"Download {report_path.name}"
            )


# ==================================================
# ABOUT PROJECT
# ==================================================

elif selected_page == "About Project":

    st.title(
        "ℹ️ About Project"
    )

    st.subheader(
        config.PROJECT_NAME
    )

    st.write(
        "Project Version:",
        config.PROJECT_VERSION
    )

    st.write(
        "Project Author:",
        config.PROJECT_AUTHOR
    )

    st.divider()

    st.subheader(
        "Technologies Used"
    )

    technologies = [

        "Python",

        "Streamlit",

        "Pandas",

        "Matplotlib",

        "Plotly",

        "CSV",

        "Git",

        "GitHub"

    ]

    for technology in technologies:

        st.write(
            "✓",
            technology
        )

    st.divider()

    st.subheader(
        "Project Objectives"
    )

    st.write(
        """
        1. Analyze fitness applications.
        2. Compare workout features.
        3. Study subscription models.
        4. Research social media platforms.
        5. Analyze competitor strengths.
        6. Build an interactive dashboard.
        7. Generate downloadable reports.
        """
    )


# ==================================================
# FOOTER
# ==================================================

st.sidebar.divider()

st.sidebar.caption(
    "Fitness App Competitive Analysis"
)

st.sidebar.caption(
    f"Version: {config.PROJECT_VERSION}"
)
