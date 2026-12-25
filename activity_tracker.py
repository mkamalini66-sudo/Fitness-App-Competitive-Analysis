
import streamlit as st
import pandas as pd
from datetime import datetime
from pathlib import Path
import config


ACTIVITY_FILE = config.DATA_DIR / "activity_logs.csv"

ACTIVITY_COLUMNS = [
    "Username",
    "Activity",
    "Page",
    "Timestamp"
]


def initialize_activity_file():

    config.DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not ACTIVITY_FILE.exists():

        pd.DataFrame(
            columns=ACTIVITY_COLUMNS
        ).to_csv(
            ACTIVITY_FILE,
            index=False
        )


def load_activities():

    initialize_activity_file()

    try:
        return pd.read_csv(
            ACTIVITY_FILE
        ).fillna("")

    except Exception:
        return pd.DataFrame(
            columns=ACTIVITY_COLUMNS
        )


def log_activity(username, activity, page=""):

    initialize_activity_file()

    new_activity = pd.DataFrame([{
        "Username": username,
        "Activity": activity,
        "Page": page,
        "Timestamp": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    }])

    existing = load_activities()

    updated = pd.concat(
        [existing, new_activity],
        ignore_index=True
    )

    updated.to_csv(
        ACTIVITY_FILE,
        index=False
    )


def show_activity_history():

    st.title("📊 Activity History")

    username = st.session_state.get(
        "username", ""
    )

    activities = load_activities()

    if activities.empty:
        st.info("No activity records available.")
        return

    user_activities = activities[
        activities["Username"].astype(str).str.lower()
        == username.lower()
    ]

    st.subheader("My Activity History")

    st.metric(
        "My Total Activities",
        len(user_activities)
    )

    if user_activities.empty:
        st.info("No activity history found.")
    else:
        st.dataframe(
            user_activities.sort_values(
                "Timestamp",
                ascending=False
            ),
            width="stretch",
            hide_index=True
        )


def show_admin_activity_history():

    st.title("🛡️ All User Activity Logs")

    activities = load_activities()

    if activities.empty:
        st.info("No activity records available.")
        return

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Activities",
            len(activities)
        )

    with col2:
        st.metric(
            "Active User Records",
            activities["Username"].nunique()
        )

    st.divider()

    selected_user = st.selectbox(
        "Filter by Username",
        ["All Users"] + sorted(
            activities["Username"].unique().tolist()
        )
    )

    filtered = activities.copy()

    if selected_user != "All Users":
        filtered = filtered[
            filtered["Username"] == selected_user
        ]

    filtered = filtered.sort_values(
        "Timestamp",
        ascending=False
    )

    st.dataframe(
        filtered,
        width="stretch",
        hide_index=True
    )

    csv_data = filtered.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Activity Logs",
        data=csv_data,
        file_name="activity_logs.csv",
        mime="text/csv"
    )
