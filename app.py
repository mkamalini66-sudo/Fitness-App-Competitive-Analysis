import streamlit as st
import pandas as pd
import logging
import zipfile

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
# ==========================================
# OPTIONAL IMPORTS
# ==========================================

try:
    from analytics import show_dashboard_analytics
    ANALYTICS_AVAILABLE = True
except ImportError:
    show_dashboard_analytics = None
    ANALYTICS_AVAILABLE = False


try:
    from analytics_report import generate_pdf_report
    PDF_REPORT_AVAILABLE = True
except ImportError:
    generate_pdf_report = None
    PDF_REPORT_AVAILABLE = False


try:
    from backup_manager import (
        create_project_backup,
        get_backup_files,
        delete_backup
    )
    BACKUP_AVAILABLE = True
except ImportError:
    create_project_backup = None
    get_backup_files = None
    delete_backup = None
    BACKUP_AVAILABLE = False


try:
    from backup_scheduler import show_backup_scheduler
    BACKUP_SCHEDULER_AVAILABLE = True
except ImportError:
    show_backup_scheduler = None
    BACKUP_SCHEDULER_AVAILABLE = False
    # ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Fitness App Competitive Analysis",
    page_icon="💪",
    layout="wide"
)
# ==========================================
# DIRECTORIES AND LOGGING
# ==========================================

for folder in [
    config.DATA_DIR,
    config.REPORTS_DIR,
    config.IMAGES_DIR,
    config.LOGS_DIR
]:
    folder.mkdir(parents=True, exist_ok=True)


logging.basicConfig(
    filename=str(config.LOGS_DIR / "dashboard.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
# ==========================================
# HELPER FUNCTIONS
# ==========================================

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
        logging.exception("CSV loading error: %s", error)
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


def show_csv_page(title, file_path, description=""):
    st.title(title)

    if description:
        st.write(description)

    df = load_csv(file_path)

    if df.empty:
        st.warning("No data available.")
        return
    show_dataframe(df)

    st.download_button(
        "Download CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=Path(file_path).name,
        mime="text/csv",
        key=f"csv_{Path(file_path).name}"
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

def create_excel_report():
    output = BytesIO()

    datasets = {
        "Fitness Apps": config.FITNESS_DATA,
        "Verified Research": config.VERIFIED_DATA,
        "Social Media": config.SOCIAL_DATA,
        "Competitor Scorecard": config.SCORECARD_DATA,
        "Research Tracker": config.DATA_DIR / "research_tracker.csv",
        "Activity Logs": config.DATA_DIR / "activity_logs.csv",
        "Notifications": config.DATA_DIR / "notifications.csv",
        "Users": config.DATA_DIR / "users.csv"
    }
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for sheet_name, file_path in datasets.items():
            df = load_csv(file_path)

            if sheet_name == "Users":
                df = df.drop(
                    columns=["Salt", "Password_Hash"],
                    errors="ignore"
                )

            if df.empty:
                df = pd.DataFrame({
                    "Information": ["No data available"]
                })

            df.to_excel(
                writer,
                sheet_name=sheet_name[:31],
                index=False
            )

    output.seek(0)
    return output
# ==========================================
# DAY 92 - SAFE BACKUP RESTORE
# ==========================================

def restore_backup_safely(backup_path):
    """
    Extract backup into a separate folder.
    Does not overwrite original project files.
    """

    backup_path = Path(backup_path).resolve()

    backup_root = (
        Path(config.BASE_DIR).resolve() / "backups"
    )

    restore_root = backup_root / "restored"

    restore_root.mkdir(parents=True, exist_ok=True)

    if not backup_path.exists():
        raise FileNotFoundError("Backup file not found.")

    if backup_path.suffix.lower() != ".zip":
        raise ValueError("Only ZIP backup files are supported.")

    # Ensure selected backup belongs to backups directory.
    if backup_root not in backup_path.parents:
        raise ValueError("Invalid backup location.")

    if restore_root in backup_path.parents:
        raise ValueError("A restored folder cannot be used as a backup.")

    destination = restore_root / backup_path.stem

    if destination.exists():
        raise FileExistsError(
            "A restore folder with this name already exists."
        )

    destination.mkdir(parents=True, exist_ok=False)
    try:
        with zipfile.ZipFile(backup_path, "r") as zip_file:

            members = zip_file.infolist()

            if len(members) > 5000:
                raise ValueError(
                    "Backup contains too many files."
                )

            total_size = sum(
                member.file_size for member in members
            )

            if total_size > 500 * 1024 * 1024:
                raise ValueError(
                    "Backup is larger than the 500 MB restore limit."
                )

            corrupted_file = zip_file.testzip()

            if corrupted_file:
                raise ValueError(
                    f"Backup ZIP is corrupted: {corrupted_file}"
                )

            destination_resolved = destination.resolve()
            # Validate every ZIP member before extraction.
            for member in members:
                member_path = (
                    destination / member.filename
                ).resolve()

                if (
                    member_path != destination_resolved
                    and destination_resolved not in member_path.parents
                ):
                    raise ValueError(
                        "Unsafe file path detected inside ZIP."
                    )

            zip_file.extractall(destination)

        return destination

    except Exception:
        # Remove incomplete restore folder.
        import shutil
        shutil.rmtree(destination, ignore_errors=True)
        raise
# ==========================================
# DAY 92 - BACKUP MANAGEMENT PAGE
# ==========================================

def show_backup_management():

    st.title("💾 Backup & Restore Management")

    st.write(
        "Create, download, manage and safely restore "
        "your Fitness App Competitive Analysis project backups."
    )

    st.info(
        "Backups may contain user account data and project files. "
        "Only authorized administrators can access this page."
    )

    if not BACKUP_AVAILABLE:
        st.error(
            "backup_manager.py is missing or its required "
            "functions are unavailable."
        )
        return
    backup_directory = (
        Path(config.BASE_DIR) / "backups"
    )

    backup_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------
    # CREATE BACKUP
    # --------------------------------------

    st.subheader("1. Create New Backup")

    if st.button(
        "📦 Create Project Backup",
        use_container_width=True
    ):
        try:
            with st.spinner("Creating project backup..."):
                backup_path = create_project_backup()

            if backup_path and Path(backup_path).exists():

                st.success("Project backup created successfully!")

                st.write("Backup location:")
                st.code(str(backup_path))

                logging.info(
                    "Backup created by %s: %s",
                    st.session_state.get("username"),
                    backup_path
                )

                log_activity(
                    st.session_state.get("username", ""),
                    "Created Project Backup",
                    "Backup & Restore"
                )

                st.rerun()
            else:
                st.error("Backup file was not created.")

        except Exception as error:
            logging.exception("Backup creation failed")
            st.error(f"Backup creation failed: {error}")

    st.divider()

    # --------------------------------------
    # BACKUP HISTORY
    # --------------------------------------

    st.subheader("2. Existing Backup Files")

    try:
        backup_files = get_backup_files()

    except Exception as error:
        logging.exception("Could not load backup files")
        st.error(f"Unable to load backups: {error}")
        return
    if not backup_files:
        st.warning("No backup files available yet.")

    else:

        st.metric(
            "Total Backup Files",
            len(backup_files)
        )

        for index, backup_file in enumerate(backup_files):

            backup_file = Path(backup_file)

            if (
                not backup_file.exists()
                or backup_file.suffix.lower() != ".zip"
            ):
                continue

            file_size = backup_file.stat().st_size / (1024 * 1024)

            with st.container(border=True):
                st.write(f"**Backup {index + 1}**")

                st.write("File:", backup_file.name)

                st.write(
                    f"Size: {file_size:.2f} MB"
                )

                st.write(
                    "Created:",
                    pd.to_datetime(
                        backup_file.stat().st_mtime,
                        unit="s"
                    ).strftime("%d-%m-%Y %I:%M:%S %p")
                )

                col1, col2 = st.columns(2)
               # DOWNLOAD BACKUP
                with col1:
                    with open(backup_file, "rb") as file:
                        backup_data = file.read()

                    st.download_button(
                        "⬇️ Download Backup",
                        data=backup_data,
                        file_name=backup_file.name,
                        mime="application/zip",
                        key=f"backup_download_{index}",
                        use_container_width=True
                    )
               # DELETE BACKUP
                with col2:

                    confirm_delete = st.checkbox(
                        "Confirm deletion",
                        key=f"confirm_delete_{index}"
                    )

                    if st.button(
                        "🗑️ Delete Backup",
                        key=f"delete_backup_{index}",
                        disabled=not confirm_delete,
                        use_container_width=True
                    ):
                        try:
                            deleted = delete_backup(
                                backup_file.name
                            )

                            if deleted:
                                st.success("Backup deleted successfully!")

                                logging.info(
                                    "Backup deleted by %s: %s",
                                    st.session_state.get("username"),
                                    backup_file.name
                                )
                                log_activity(
                                    st.session_state.get("username", ""),
                                    "Deleted Project Backup",
                                    "Backup & Restore"
                                )

                                st.rerun()

                            else:
                                st.error("Could not delete backup.")

                        except Exception as error:
                            logging.exception("Backup deletion failed")
                            st.error(f"Delete failed: {error}")

    st.divider()
# --------------------------------------
    # RESTORE BACKUP
    # --------------------------------------

    st.subheader("3. Restore Backup")

    st.warning(
        "Restore extracts the selected ZIP into "
        "backups/restored/. It will not overwrite your live project."
    )

    current_backups = get_backup_files()

    valid_backups = [
        Path(item)
        for item in current_backups
        if Path(item).exists()
        and Path(item).suffix.lower() == ".zip"
    ]

    if not valid_backups:
        st.info("Create a backup before using restore.")
    else:

        backup_options = {
            item.name: item
            for item in valid_backups
        }

        selected_backup_name = st.selectbox(
            "Select a backup to restore",
            list(backup_options.keys())
        )

        st.caption(
            "The selected backup will be extracted into a separate folder."
        )

        confirm_restore = st.checkbox(
            "I understand that the backup will be extracted into a separate folder.",
            key="confirm_restore_backup"
        )

        if st.button(
            "♻️ Restore Selected Backup",
            disabled=not confirm_restore,
            use_container_width=True
        ):
            try:
                selected_backup = backup_options[
                    selected_backup_name
                ]

                with st.spinner("Restoring backup safely..."):
                    restored_path = restore_backup_safely(
                        selected_backup
                    )

                st.success("Backup restored successfully!")

                st.write("Restored folder:")
                st.code(str(restored_path))

                logging.info(
                    "Backup restored by %s: %s",
                    st.session_state.get("username"),
                    restored_path
                )

                log_activity(
                    st.session_state.get("username", ""),
                    "Restored Project Backup",
                    "Backup & Restore"
                )
            except Exception as error:
                logging.exception("Backup restore failed")
                st.error(f"Restore failed: {error}")

    st.divider()

    st.subheader("4. Restore Folder Information")

    st.write(
        "Restored files are stored separately under:"
    )

    st.code(
        str(backup_directory / "restored")
    )

    st.caption(
        "This feature does not automatically replace your current project files."
    )
# ==========================================
# AUTHENTICATION
# ==========================================

if not st.session_state.get("authenticated", False):
    show_authentication()
    st.stop()


username = st.session_state.get("username", "")

if not username:
    st.error("User session not found. Please login again.")
    st.stop()


user_role = get_user_role(username)
# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("💪 Fitness Analysis")
st.sidebar.write(f"Welcome, **{username}**")
st.sidebar.caption(f"Role: {user_role}")
st.sidebar.divider()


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
admin_pages = [
    "Admin Dashboard",
    "All User Activity Logs",
    "Admin Notification Panel",
    "Dashboard Analytics",
    "Backup & Restore",
    "Backup Scheduler"
]


pages = (
    user_pages + admin_pages
    if user_role == "Admin"
    else user_pages
)

selected_page = st.sidebar.radio(
    "Navigation",
    pages
)
# ==========================================
# LOGOUT
# ==========================================

st.sidebar.divider()

if st.sidebar.button(
    "🚪 Logout",
    use_container_width=True
):
    logout_user()
    st.rerun()
# ==========================================
# ACTIVITY TRACKING
# ==========================================

if st.session_state.get("last_logged_page") != selected_page:

    log_activity(
        username,
        "Viewed Page",
        selected_page
    )

    st.session_state["last_logged_page"] = selected_page

    logging.info(
        "%s opened %s",
        username,
        selected_page
    )
# ==========================================
# HOME
# ==========================================

if selected_page == "Home":

    st.title("💪 Fitness App Competitive Analysis")

    st.subheader(
        "A Comparative Study of Nike Training Club and Freeletics"
    )

    st.write(
        """
        This project compares fitness applications based on
        workout features, subscription models, social media
        presence and competitive position.
        """
    )
    fitness_df = load_csv(config.FITNESS_DATA)
    verified_df = load_csv(config.VERIFIED_DATA)
    social_df = load_csv(config.SOCIAL_DATA)

    col1, col2, col3 = st.columns(3)

    col1.metric("Fitness Applications", len(fitness_df))
    col2.metric("Verified Research Records", len(verified_df))
    col3.metric("Social Media Records", len(social_df))

    st.divider()
    st.subheader("Applications Under Study")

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
    st.subheader("Project Objectives")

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
# ==========================================
# APPLICATION COMPARISON
# ==========================================

elif selected_page == "Application Comparison":

    st.title("📊 Application Comparison")

    df = load_csv(config.FITNESS_DATA)
    show_dataframe(df)

    if (
        not df.empty
        and "Workout_Types" in df.columns
        and "App_Name" in df.columns
    ):

        comparison = []

        for _, row in df.iterrows():

            workout_types = str(
                row["Workout_Types"]
            ).split(";")
        comparison.append({
                "App_Name": row["App_Name"],
                "Workout_Count": len([
                    item for item in workout_types
                    if item.strip()
                ])
            })

        comparison_df = pd.DataFrame(comparison)

        st.subheader("Workout Type Comparison")
        st.bar_chart(
            comparison_df.set_index("App_Name")
        )

        show_dataframe(comparison_df)
# ==========================================
# VERIFIED RESEARCH
# ==========================================

elif selected_page == "Verified Research":

    show_csv_page(
        "✅ Verified Research",
        config.VERIFIED_DATA,
        "Research information collected from official sources."
    )

    image_path = (
        config.IMAGES_DIR / "verified_workout_comparison.png"
    )

    if image_path.exists():
        st.image(
            str(image_path),
            use_container_width=True
        )
# ==========================================
# SOCIAL MEDIA RESEARCH
# ==========================================

elif selected_page == "Social Media Research":

    show_csv_page(
        "📱 Social Media Research",
        config.SOCIAL_DATA,
        "Social media accounts and verification status."
    )

    image_path = (
        config.IMAGES_DIR / "verified_social_media.png"
    )

    if image_path.exists():
        st.image(
            str(image_path),
            use_container_width=True
        )
# ==========================================
# COMPETITOR SCORECARD
# ==========================================

elif selected_page == "Competitor Scorecard":

    show_csv_page(
        "🏆 Competitor Scorecard",
        config.SCORECARD_DATA,
        "Comparison of competitor research status."
    )

    image_path = (
    config.IMAGES_DIR / "competitor_scorecard.png"
)

if image_path.exists():
    try:
        st.image(
            str(image_path),
            use_container_width=True
        )
    except Exception as error:
        st.warning(
            "Scorecard image is not valid. "
            "Please regenerate the chart. "
            "The scorecard data is still available."
        )

# ==========================================
# SEO ANALYSIS
# ==========================================

elif selected_page == "SEO Analysis":

    show_csv_page(
        "🔍 SEO Analysis",
        config.REPORTS_DIR / "seo_analysis_results.csv"
    )
# ==========================================
# DATA VALIDATION
# ==========================================

elif selected_page == "Data Validation":

    show_csv_page(
        "🛡️ Data Validation",
        config.REPORTS_DIR / "data_validation_report.csv"
    )


# ==========================================
# RESEARCH TRACKER
# ==========================================

elif selected_page == "Research Tracker":

    st.title("📋 Research Tracker")
    show_research_tracker()
# ==========================================
# NOTIFICATION CENTER
# ==========================================

elif selected_page == "Notification Center":

    show_notification_center(username)


# ==========================================
# ADMIN NOTIFICATION PANEL
# ==========================================

elif selected_page == "Admin Notification Panel":

    if user_role != "Admin":
        st.error("Access denied. Admin only.")
    else:
        show_admin_notification_panel()
# ==========================================
# USER PROFILE
# ==========================================

elif selected_page == "User Profile":

    st.title("👤 User Profile")
    show_user_profile()


# ==========================================
# CHANGE PASSWORD
# ==========================================

elif selected_page == "Change Password":

    st.title("🔐 Change Password")
    show_change_password()
# ==========================================
# MY ACTIVITY HISTORY
# ==========================================

elif selected_page == "My Activity History":

    st.title("📜 My Activity History")
    show_activity_history()


# ==========================================
# ADMIN DASHBOARD
# ==========================================

elif selected_page == "Admin Dashboard":

    if user_role != "Admin":
        st.error("Access denied. Admin only.")
    else:
        show_admin_dashboard()
# ==========================================
# ALL USER ACTIVITY LOGS
# ==========================================

elif selected_page == "All User Activity Logs":

    if user_role != "Admin":
        st.error("Access denied. Admin only.")
    else:
        show_admin_activity_history()


# ==========================================
# DASHBOARD ANALYTICS
# ==========================================

elif selected_page == "Dashboard Analytics":

    if user_role != "Admin":
        st.error("Access denied. Admin only.")

    elif not ANALYTICS_AVAILABLE:
        st.error(
            "Dashboard Analytics function is missing from analytics.py."
        )

        st.info(
            "Please share your current analytics.py file so it can be corrected."
        )

    else:
        show_dashboard_analytics()


# ==========================================
# DAY 92 - BACKUP & RESTORE
# ==========================================

elif selected_page == "Backup & Restore":

    if user_role != "Admin":
        st.error("Access denied. Admin only.")
    else:
        show_backup_management()
# ==========================================
# DAY 93 - AUTOMATED BACKUP SCHEDULER
# ==========================================

elif selected_page == "Backup Scheduler":

    if user_role != "Admin":
        st.error("Access denied. Admin only.")

    elif not BACKUP_SCHEDULER_AVAILABLE:
        st.error(
            "backup_scheduler.py is missing or "
            "show_backup_scheduler() is unavailable."
        )
        st.info(
            "Create backup_scheduler.py in the project root "
            "and ensure it contains show_backup_scheduler()."
        )

    else:
        show_backup_scheduler()
# ==========================================
# DOWNLOAD REPORTS
# ==========================================

elif selected_page == "Download Reports":

    st.title("📥 Download Project Reports")

    st.subheader("📊 Complete Excel Report")

    try:

        excel_file = create_excel_report()

        st.download_button(
            "Download Complete Excel Report",
            data=excel_file,
            file_name="Fitness_App_Complete_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as error:
        logging.exception("Excel report generation failed")
        st.error(f"Excel report error: {error}")

    st.divider()
    st.subheader("📄 Automated Analytics PDF Report")

    if not PDF_REPORT_AVAILABLE:

        st.warning(
            "analytics_report.py is missing or does not contain "
            "generate_pdf_report(). Other dashboard features are available."
        )

    else:

        if st.button("Generate Analytics PDF"):

            try:

                with st.spinner("Generating PDF report..."):

                    pdf_path = generate_pdf_report()

                if pdf_path and Path(pdf_path).exists():

                    st.session_state["generated_pdf_path"] = str(
                        pdf_path
                    )
                    st.success("PDF report generated successfully!")

                else:
                    st.error("PDF file was not created.")

            except Exception as error:

                logging.exception("PDF generation failed")
                st.error(f"PDF generation failed: {error}")

        generated_pdf = st.session_state.get(
            "generated_pdf_path"
        )

        if generated_pdf and Path(generated_pdf).exists():

            with open(generated_pdf, "rb") as file:
                pdf_data = file.read()

            st.download_button(
                "⬇️ Download Analytics PDF",
                data=pdf_data,
                file_name="Fitness_App_Analytics_Report.pdf",
                mime="application/pdf"
            )

    st.divider()
    st.subheader("📁 Individual Reports")
    report_files = [
        config.PDF_REPORT,
        config.REPORTS_DIR / "Fitness_App_Analytics_Report.pdf",
        config.REPORTS_DIR / "competitor_analysis.md",
        config.REPORTS_DIR / "final_competitor_analysis_report.md",
        config.REPORTS_DIR / "seo_analysis_results.csv",
        config.REPORTS_DIR / "verified_social_media_results.csv",
        config.REPORTS_DIR / "competitor_research_summary.csv",
        config.REPORTS_DIR / "data_validation_report.csv"
    ]

    for report_file in report_files:

        if Path(report_file).exists():

            show_download_button(
                report_file,
                f"Download {Path(report_file).name}"
            )
# ==========================================
# ABOUT PROJECT
# ==========================================

elif selected_page == "About Project":

    st.title("ℹ️ About Project")

    st.subheader(config.PROJECT_NAME)

    st.write(
        "Project Version:",
        config.PROJECT_VERSION
    )

    st.write(
        "Project Author:",
        config.PROJECT_AUTHOR
    )

    st.divider()
    st.subheader("Technologies Used")

    for technology in [
        "Python",
        "Streamlit",
        "Pandas",
        "Matplotlib",
        "ReportLab",
        "OpenPyXL",
        "CSV",
        "Git",
        "GitHub"
    ]:
        st.write("✓", technology)

    st.divider()
    st.subheader("Project Objectives")

    st.write(
        """
        1. Analyze fitness applications.
        2. Compare workout features.
        3. Study subscription models.
        4. Research social media platforms.
        5. Analyze competitor strengths.
        6. Build an interactive dashboard.
        7. Generate downloadable reports.
        8. Track user activity.
        9. Generate automated PDF analytics reports.
        10. Create and manage project backups.
        11. Configure automated daily and weekly backup schedules.
        """
    )
# ==========================================
# FOOTER
# ==========================================

st.sidebar.divider()
st.sidebar.caption("Fitness App Competitive Analysis")
st.sidebar.caption(
    f"Version: {config.PROJECT_VERSION}"
)


