
import streamlit as st
import pandas as pd
import hashlib
import secrets
import hmac
from datetime import datetime
import config

USER_FILE = config.DATA_DIR / "users.csv"

USER_COLUMNS = [
    "Username",
    "Salt",
    "Password_Hash",
    "Created_At"
]


def initialize_users():
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not USER_FILE.exists():
        pd.DataFrame(columns=USER_COLUMNS).to_csv(
            USER_FILE, index=False
        )
        return

    users = pd.read_csv(USER_FILE, dtype=str).fillna("")

    # Preserve existing accounts and add the new date column.
    if "Created_At" not in users.columns:
        users["Created_At"] = ""

    for column in USER_COLUMNS:
        if column not in users.columns:
            users[column] = ""

    users = users[USER_COLUMNS]
    users.to_csv(USER_FILE, index=False)


def load_users():
    initialize_users()

    return pd.read_csv(
        USER_FILE,
        dtype=str
    ).fillna("")


def save_users(users):
    users.to_csv(USER_FILE, index=False)


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    ).hex()


def register_user(username, password):
    username = username.strip()

    if len(username) < 3:
        return False, "Username must contain at least 3 characters."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    users = load_users()

    if users["Username"].str.lower().eq(username.lower()).any():
        return False, "Username already exists."

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    new_user = pd.DataFrame([{
        "Username": username,
        "Salt": salt,
        "Password_Hash": password_hash,
        "Created_At": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }])

    users = pd.concat([users, new_user], ignore_index=True)
    save_users(users)

    return True, "Registration successful! Please log in."


def login_user(username, password):
    users = load_users()
    username = username.strip()

    matching_users = users[
        users["Username"].str.lower() == username.lower()
    ]

    if matching_users.empty:
        return False

    user = matching_users.iloc[0]

    entered_hash = hash_password(
        password,
        user["Salt"]
    )

    return hmac.compare_digest(
        entered_hash,
        user["Password_Hash"]
    )


def change_user_password(username, current_password, new_password):
    users = load_users()

    matching_users = users[
        users["Username"].str.lower() == username.lower()
    ]

    if matching_users.empty:
        return False, "User account not found."

    index = matching_users.index[0]
    user = users.loc[index]

    current_hash = hash_password(
        current_password,
        user["Salt"]
    )

    if not hmac.compare_digest(
        current_hash,
        user["Password_Hash"]
    ):
        return False, "Current password is incorrect."

    if len(new_password) < 8:
        return False, "New password must contain at least 8 characters."

    if hmac.compare_digest(
        current_hash,
        hash_password(new_password, user["Salt"])
    ):
        return False, "New password must be different from the current password."

    new_salt = secrets.token_hex(16)
    new_hash = hash_password(new_password, new_salt)

    users.loc[index, "Salt"] = new_salt
    users.loc[index, "Password_Hash"] = new_hash

    save_users(users)

    return True, "Password changed successfully!"


def show_authentication():
    st.title("🔐 Fitness App Dashboard Login")
    st.write("Login or create an account to access the dashboard.")

    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Login",
                width="stretch"
            )

            if submitted:
                if login_user(username, password):
                    st.session_state["authenticated"] = True
                    st.session_state["username"] = username.strip()
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

    with register_tab:
        with st.form("register_form"):
            new_username = st.text_input("Create Username")
            new_password = st.text_input(
                "Create Password",
                type="password"
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Register",
                width="stretch"
            )

            if submitted:
                if new_password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    success, message = register_user(
                        new_username,
                        new_password
                    )

                    if success:
                        st.success(message)
                    else:
                        st.error(message)


def show_change_password():
    st.title("🔑 Change Password")

    username = st.session_state.get("username", "")

    if not username:
        st.error("User session not found. Please log in again.")
        return

    st.write(f"Account: **{username}**")

    with st.form("change_password_form"):
        current_password = st.text_input(
            "Current Password",
            type="password"
        )

        new_password = st.text_input(
            "New Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm New Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Update Password",
            width="stretch"
        )

        if submitted:
            if not current_password or not new_password or not confirm_password:
                st.error("Please fill in all password fields.")

            elif new_password != confirm_password:
                st.error("New passwords do not match.")

            else:
                success, message = change_user_password(
                    username,
                    current_password,
                    new_password
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)


def show_user_profile():
    st.title("👤 User Profile")

    username = st.session_state.get("username", "")

    if not username:
        st.error("Please log in again.")
        return

    users = load_users()

    matching_users = users[
        users["Username"].str.lower() == username.lower()
    ]

    if matching_users.empty:
        st.error("User profile not found.")
        return

    user = matching_users.iloc[0]

    st.subheader("Account Information")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Username", user["Username"])

    with col2:
        st.metric("Account Status", "Active")

    st.divider()

    st.write("**Username:**", user["Username"])

    created_at = user.get("Created_At", "")

    if created_at:
        st.write("**Registered On:**", created_at)
    else:
        st.write(
            "**Registered On:** Date unavailable for this older account"
        )

    st.write("**Password:** Protected using password hashing")
    st.info(
        "For account security, never share your password with anyone."
    )


def logout_user():
    st.session_state["authenticated"] = False
    st.session_state["username"] = ""
    st.rerun()
