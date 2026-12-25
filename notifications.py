
import streamlit as st
import pandas as pd
from datetime import datetime
import uuid

import config
from auth import get_user_role


NOTIFICATION_FILE = config.DATA_DIR / "notifications.csv"

COLUMNS = [
    "Notification_ID",
    "Username",
    "Message",
    "Type",
    "Created_At",
    "Is_Read"
]


def initialize_notifications():
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not NOTIFICATION_FILE.exists():
        pd.DataFrame(columns=COLUMNS).to_csv(
            NOTIFICATION_FILE,
            index=False
        )


def load_notifications():
    initialize_notifications()

    try:
        df = pd.read_csv(NOTIFICATION_FILE)

        for column in COLUMNS:
            if column not in df.columns:
                df[column] = ""

        return df[COLUMNS]

    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        return pd.DataFrame(columns=COLUMNS)


def save_notifications(df):
    df.to_csv(NOTIFICATION_FILE, index=False)


def send_notification(username, message, notification_type="Info"):
    if not username or not message.strip():
        return False

    df = load_notifications()

    new_notification = {
        "Notification_ID": str(uuid.uuid4()),
        "Username": str(username),
        "Message": message.strip(),
        "Type": notification_type,
        "Created_At": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "Is_Read": False
    }

    df = pd.concat(
        [df, pd.DataFrame([new_notification])],
        ignore_index=True
    )

    save_notifications(df)
    return True


def send_broadcast_notification(
    message,
    notification_type="Announcement"
):
    users_file = config.DATA_DIR / "users.csv"

    if not users_file.exists():
        return 0

    users = pd.read_csv(users_file)

    if "Username" not in users.columns:
        return 0

    usernames = users["Username"].dropna().astype(str).unique()

    count = 0

    for username in usernames:
        if send_notification(
            username,
            message,
            notification_type
        ):
            count += 1

    return count


def mark_notification_read(notification_id, username):
    df = load_notifications()

    mask = (
        (df["Notification_ID"].astype(str) == str(notification_id))
        & (df["Username"].astype(str) == str(username))
    )

    df.loc[mask, "Is_Read"] = True
    save_notifications(df)


def mark_all_notifications_read(username):
    df = load_notifications()

    mask = df["Username"].astype(str) == str(username)

    df.loc[mask, "Is_Read"] = True
    save_notifications(df)


def show_notification_center(username):
    st.title("🔔 Notification Center")

    if not username:
        st.error("Please login first.")
        return

    df = load_notifications()

    user_notifications = df[
        df["Username"].astype(str) == str(username)
    ].copy()

    if user_notifications.empty:
        st.info("You don't have any notifications yet.")
        return

    user_notifications = user_notifications.sort_values(
        "Created_At",
        ascending=False
    )

    is_read = (
        user_notifications["Is_Read"]
        .astype(str)
        .str.lower()
        .isin(["true", "1", "yes"])
    )

    unread_count = int((~is_read).sum())

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Notifications",
        len(user_notifications)
    )

    col2.metric(
        "Unread Notifications",
        unread_count
    )

    if unread_count > 0:
        if st.button(
            "Mark All as Read",
            key="mark_all_notifications"
        ):
            mark_all_notifications_read(username)
            st.success("All notifications marked as read!")
            st.rerun()

    st.divider()

    for _, notification in user_notifications.iterrows():

        notification_is_read = (
            str(notification["Is_Read"]).lower()
            in ["true", "1", "yes"]
        )

        with st.container(border=True):

            if notification_is_read:
                st.caption("✓ Read")
            else:
                st.caption("🔵 Unread")

            st.subheader(str(notification["Type"]))
            st.write(str(notification["Message"]))

            st.caption(
                "Received: " + str(notification["Created_At"])
            )

            if not notification_is_read:
                if st.button(
                    "Mark as Read",
                    key=f"read_{notification['Notification_ID']}"
                ):
                    mark_notification_read(
                        notification["Notification_ID"],
                        username
                    )
                    st.rerun()


def show_admin_notification_panel():
    st.title("📢 Admin Notification Panel")

    username = st.session_state.get("username")

    if get_user_role(username) != "Admin":
        st.error("Access denied. Admin only.")
        return

    users_file = config.DATA_DIR / "users.csv"

    if not users_file.exists():
        st.warning("No registered users found.")
        return

    users = pd.read_csv(users_file)

    if "Username" not in users.columns:
        st.error("Username column not found.")
        return

    usernames = (
        users["Username"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    if not usernames:
        st.warning("No users available.")
        return

    tab1, tab2 = st.tabs([
        "Send to One User",
        "Broadcast to Everyone"
    ])

    with tab1:

        st.subheader("Individual Notification")

        selected_user = st.selectbox(
            "Select Username",
            usernames
        )

        message = st.text_area(
            "Notification Message",
            key="individual_message"
        )

        notification_type = st.selectbox(
            "Notification Type",
            ["Info", "Success", "Warning", "Important"],
            key="individual_type"
        )

        if st.button("Send Notification"):

            if not message.strip():
                st.error("Please enter a message.")

            elif send_notification(
                selected_user,
                message,
                notification_type
            ):
                st.success(
                    f"Notification sent to {selected_user}!"
                )
                st.rerun()

    with tab2:

        st.subheader("Broadcast Announcement")

        broadcast_message = st.text_area(
            "Announcement Message",
            key="broadcast_message"
        )

        if st.button("Send to All Users"):

            if not broadcast_message.strip():
                st.error("Please enter an announcement.")

            else:
                count = send_broadcast_notification(
                    broadcast_message,
                    "Announcement"
                )

                st.success(
                    f"Announcement sent to {count} users!"
                )
                st.rerun()
