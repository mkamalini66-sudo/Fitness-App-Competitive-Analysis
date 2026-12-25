
import streamlit as st
import pandas as pd
import config

from pathlib import Path


def load_file(file_path):
    path = Path(file_path)

    if not path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(path)

    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        return pd.DataFrame()


def show_dashboard_analytics():

    st.title("📊 Dashboard Analytics")

    st.write(
        "User statistics, login activity and project usage analytics."
    )

    # ---------------------------------
    # LOAD DATA
    # ---------------------------------

    users = load_file(config.DATA_DIR / "users.csv")

    activities = load_file(
        config.DATA_DIR / "activity_logs.csv"
    )

    notifications = load_file(
        config.DATA_DIR / "notifications.csv"
    )

    # ---------------------------------
    # USER STATISTICS
    # ---------------------------------

    st.header("👥 User Statistics")

    total_users = len(users)

    if not users.empty and "Role" in users.columns:

        admin_count = (
            users["Role"].astype(str).str.lower() == "admin"
        ).sum()

        normal_users = total_users - admin_count

    else:
        admin_count = 0
        normal_users = total_users

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Users", total_users)
    col2.metric("Admin Users", int(admin_count))
    col3.metric("Normal Users", int(normal_users))

    # ---------------------------------
    # USER ROLE CHART
    # ---------------------------------

    if not users.empty and "Role" in users.columns:

        st.subheader("User Role Distribution")

        role_data = (
            users["Role"]
            .fillna("User")
            .value_counts()
        )

        st.bar_chart(role_data)

    st.divider()

    # ---------------------------------
    # ACTIVITY STATISTICS
    # ---------------------------------

    st.header("📈 Activity Statistics")

    if activities.empty:

        st.info("No activity data available.")

    else:

        required_columns = [
            "Username",
            "Activity",
            "Page",
            "Timestamp"
        ]

        if all(
            column in activities.columns
            for column in required_columns
        ):

            activities["Timestamp"] = pd.to_datetime(
                activities["Timestamp"],
                errors="coerce"
            )

            activities = activities.dropna(
                subset=["Timestamp"]
            )

            total_activities = len(activities)

            unique_active_users = (
                activities["Username"].nunique()
            )

            login_count = (
                activities["Activity"].astype(str)
                .str.lower() == "login"
            ).sum()

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Activities",
                total_activities
            )

            col2.metric(
                "Active Users",
                unique_active_users
            )

            col3.metric(
                "Login Events",
                int(login_count)
            )

            # DAILY ACTIVITY

            st.subheader("Daily Activity")

            daily_activity = (
                activities
                .set_index("Timestamp")
                .resample("D")
                .size()
            )

            st.line_chart(daily_activity)

            # ACTIVITY TYPE

            st.subheader("Activity Type Distribution")

            activity_types = (
                activities["Activity"]
                .value_counts()
            )

            st.bar_chart(activity_types)

            # MOST ACTIVE USERS

            st.subheader("Most Active Users")

            active_users = (
                activities["Username"]
                .value_counts()
                .head(10)
            )

            st.bar_chart(active_users)

            st.dataframe(
                active_users.rename("Activity_Count"),
                use_container_width=True
            )

            # MOST VISITED PAGES

            st.subheader("Most Visited Pages")

            page_visits = (
                activities["Page"]
                .value_counts()
                .head(10)
            )

            st.bar_chart(page_visits)

            # DAILY LOGIN REPORT

            st.subheader("Daily Login Report")

            login_data = activities[
                activities["Activity"].astype(str)
                .str.lower() == "login"
            ].copy()

            if not login_data.empty:

                login_data["Date"] = (
                    login_data["Timestamp"].dt.date
                )

                daily_logins = (
                    login_data.groupby("Date")
                    .size()
                    .reset_index(name="Login_Count")
                )

                st.dataframe(
                    daily_logins,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No login records available.")

        else:

            st.warning(
                "Activity CSV is missing required columns."
            )

    st.divider()

    # ---------------------------------
    # NOTIFICATION STATISTICS
    # ---------------------------------

    st.header("🔔 Notification Statistics")

    if notifications.empty:

        st.info("No notification records available.")

    else:

        total_notifications = len(notifications)

        if "Is_Read" in notifications.columns:

            read_status = (
                notifications["Is_Read"]
                .astype(str)
                .str.lower()
                .isin(["true", "1", "yes"])
            )

            read_count = int(read_status.sum())
            unread_count = total_notifications - read_count

        else:

            read_count = 0
            unread_count = total_notifications

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Notifications",
            total_notifications
        )

        col2.metric(
            "Read Notifications",
            read_count
        )

        col3.metric(
            "Unread Notifications",
            unread_count
        )

        if "Type" in notifications.columns:

            st.subheader("Notification Type Distribution")

            st.bar_chart(
                notifications["Type"].value_counts()
            )

    st.divider()

    # ---------------------------------
    # DOWNLOAD ANALYTICS
    # ---------------------------------

    st.header("📥 Download Analytics")

    if not activities.empty:

        st.download_button(
            "Download Activity Analytics CSV",
            data=activities.to_csv(index=False).encode("utf-8"),
            file_name="activity_analytics.csv",
            mime="text/csv"
        )

    if not users.empty:

        st.download_button(
            "Download User Statistics CSV",
            data=users.to_csv(index=False).encode("utf-8"),
            file_name="user_statistics.csv",
            mime="text/csv"
        )

    st.success("Dashboard analytics loaded successfully!")
