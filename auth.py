
import streamlit as st
import pandas as pd
import hashlib
import secrets
import hmac
import os
from datetime import datetime
import config

from activity_tracker import log_activity

USER_FILE = config.DATA_DIR / "users.csv"

USER_COLUMNS = [
    "Username",
    "Salt",
    "Password_Hash",
    "Created_At",
    "Role"
]


def get_admin_registration_code():
    code = os.environ.get("ADMIN_REGISTRATION_CODE", "").strip()

    if code:
        return code

    try:
        return str(
            st.secrets["ADMIN_REGISTRATION_CODE"]
        ).strip()
    except Exception:
        return ""


def initialize_users():
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not USER_FILE.exists():
        pd.DataFrame(columns=USER_COLUMNS).to_csv(
            USER_FILE, index=False
        )
        return

    users = pd.read_csv(USER_FILE, dtype=str).fillna("")

    for column in USER_COLUMNS:
        if column not in users.columns:
            users[column] = "User" if column == "Role" else ""

    users["Role"] = users["Role"].replace("", "User")
    users = users[USER_COLUMNS]

    users.to_csv(USER_FILE, index=False)


def load_users():
    initialize_users()
    return pd.read_csv(USER_FILE, dtype=str).fillna("")


def save_users(users):
    users.to_csv(USER_FILE, index=False)


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    ).hex()


def register_user(username, password, requested_role="User", admin_code=""):

    username = username.strip()

    if len(username) < 3:
        return False, "Username must contain at least 3 characters."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if requested_role not in ["Admin", "User"]:
        return False, "Invalid role selected."

    if requested_role == "Admin":
        expected_code = get_admin_registration_code()

        if not expected_code:
            return False, "Admin registration is not configured. Contact the administrator."

        if not hmac.compare_digest(
            admin_code.strip(),
            expected_code
        ):
            return False, "Incorrect Admin Secret Code."

    users = load_users()

    if users["Username"].str.lower().eq(username.lower()).any():
        return False, "Username already exists."

    salt = secrets.token_hex(16)

    password_hash = hash_password(password, salt)

    new_user = pd.DataFrame([{
        "Username": username,
        "Salt": salt,
        "Password_Hash": password_hash,
        "Created_At": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Role": requested_role
    }])

    users = pd.concat(
        [users, new_user],
        ignore_index=True
    )

    save_users(users)

    return True, f"{requested_role} registration successful! Please log in."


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


def get_user_role(username):

    users = load_users()

    matching_users = users[
        users["Username"].str.lower() == username.lower()
    ]

    if matching_users.empty:
        return "User"

    role = matching_users.iloc[0].get("Role", "User")

    return role if role in ["Admin", "User"] else "User"


def change_user_role(username, new_role):

    if new_role not in ["Admin", "User"]:
        return False, "Invalid role."

    users = load_users()

    matching_users = users[
        users["Username"].str.lower() == username.lower()
    ]

    if matching_users.empty:
        return False, "User not found."

    index = matching_users.index[0]

    users.loc[index, "Role"] = new_role

    save_users(users)

    return True, f"{username}'s role updated to {new_role}."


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

    new_salt = secrets.token_hex(16)
    new_hash = hash_password(new_password, new_salt)

    users.loc[index, "Salt"] = new_salt
    users.loc[index, "Password_Hash"] = new_hash

    save_users(users)

    return True, "Password changed successfully!"


def show_authentication():

    st.title("🔐 Fitness App Dashboard Login")

    login_tab, register_tab = st.tabs([
        "Login",
        "Register"
    ])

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

                    log_activity(
                        username.strip(),
                        "Login",
                        "Login Page"
                    )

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

            selected_role = st.selectbox(
                "Select Role",
                ["User", "Admin"]
            )

            admin_code = st.text_input(
                "Admin Secret Code",
                type="password",
                help="Required only when registering as Admin."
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
                        new_password,
                        selected_role,
                        admin_code
                    )

                    if success:
                        st.success(message)
                    else:
                        st.error(message)


def show_change_password():

    st.title("🔑 Change Password")

    username = st.session_state.get("username", "")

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
                st.error("Please fill in all fields.")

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

    users = load_users()

    matching_users = users[
        users["Username"].str.lower() == username.lower()
    ]

    if matching_users.empty:
        st.error("User profile not found.")
        return

    user = matching_users.iloc[0]

    st.metric("Username", user["Username"])
    st.metric("Account Status", "Active")
    st.metric("Account Role", user["Role"])

    if user["Created_At"]:
        st.write("Registered On:", user["Created_At"])
    else:
        st.write("Registration date unavailable.")


def show_admin_dashboard():

    st.title("🛡️ Admin Dashboard")

    current_username = st.session_state.get("username", "")

    if get_user_role(current_username) != "Admin":
        st.error("Access denied.")
        return

    users = load_users()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Users", len(users))

    col2.metric(
        "Administrators",
        int((users["Role"] == "Admin").sum())
    )

    col3.metric(
        "Normal Users",
        int((users["Role"] == "User").sum())
    )

    st.subheader("Registered Users")

    st.dataframe(
        users[["Username", "Created_At", "Role"]],
        width="stretch",
        hide_index=True
    )

    st.subheader("Manage User Roles")

    if users.empty:
        st.info("No users registered.")
        return

    selected_user = st.selectbox(
        "Select User",
        users["Username"].tolist()
    )

    if selected_user.lower() == current_username.lower():
        st.warning("You cannot change your own role here.")
        return

    current_role = users.loc[
        users["Username"] == selected_user,
        "Role"
    ].iloc[0]

    new_role = st.selectbox(
        "Choose Role",
        ["User", "Admin"],
        index=0 if current_role == "User" else 1
    )

    if st.button("Update Role"):

        success, message = change_user_role(
            selected_user,
            new_role
        )

        if success:
            st.success(message)
            st.rerun()
        else:
            st.error(message)


def logout_user():

    username = st.session_state.get("username", "")

    if username:
        log_activity(
            username,
            "Logout",
            "Logout Button"
        )

    st.session_state["authenticated"] = False
    st.session_state["username"] = ""

    st.rerun()
