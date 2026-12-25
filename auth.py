
import streamlit as st
import pandas as pd
import hashlib
import secrets
import hmac
from pathlib import Path
import config


# ==========================================
# USER DATABASE
# ==========================================

USER_FILE = config.DATA_DIR / "users.csv"

USER_COLUMNS = [
    "Username",
    "Salt",
    "Password_Hash"
]


def initialize_users():

    USER_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not USER_FILE.exists():

        pd.DataFrame(
            columns=USER_COLUMNS
        ).to_csv(
            USER_FILE,
            index=False
        )


def load_users():

    initialize_users()

    try:
        return pd.read_csv(
            USER_FILE,
            dtype=str
        ).fillna("")

    except Exception:
        return pd.DataFrame(columns=USER_COLUMNS)


def save_users(users):

    users.to_csv(
        USER_FILE,
        index=False
    )


# ==========================================
# PASSWORD HASHING
# ==========================================

def hash_password(password, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    ).hex()


# ==========================================
# REGISTER USER
# ==========================================

def register_user(username, password):

    username = username.strip()

    if len(username) < 3:
        return False, "Username must contain at least 3 characters."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    users = load_users()

    existing_users = users["Username"].str.lower().tolist()

    if username.lower() in existing_users:
        return False, "Username already exists."

    salt = secrets.token_bytes(16).hex()

    password_hash = hash_password(
        password,
        salt
    )

    new_user = pd.DataFrame([{
        "Username": username,
        "Salt": salt,
        "Password_Hash": password_hash
    }])

    users = pd.concat(
        [users, new_user],
        ignore_index=True
    )

    save_users(users)

    return True, "Registration successful! Please login."


# ==========================================
# LOGIN USER
# ==========================================

def login_user(username, password):

    users = load_users()

    username = username.strip()

    matched_users = users[
        users["Username"].str.lower() == username.lower()
    ]

    if matched_users.empty:
        return False

    user = matched_users.iloc[0]

    salt = user["Salt"]

    stored_hash = user["Password_Hash"]

    entered_hash = hash_password(
        password,
        salt
    )

    return hmac.compare_digest(
        stored_hash,
        entered_hash
    )


# ==========================================
# AUTHENTICATION INTERFACE
# ==========================================

def show_authentication():

    st.title("🔐 Fitness Analytics Account")

    st.write(
        "Login or create an account to access the dashboard."
    )

    login_tab, register_tab = st.tabs(
        ["Login", "Register"]
    )

    # --------------------------------------
    # LOGIN
    # --------------------------------------

    with login_tab:

        st.subheader("Welcome Back")

        with st.form("login_form"):

            username = st.text_input(
                "Username",
                key="login_username"
            )

            password = st.text_input(
                "Password",
                type="password",
                key="login_password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:

                if login_user(username, password):

                    st.session_state.authenticated = True

                    st.session_state.username = username.strip()

                    st.success("Login successful!")

                    st.rerun()

                else:

                    st.error(
                        "Invalid username or password."
                    )

    # --------------------------------------
    # REGISTRATION
    # --------------------------------------

    with register_tab:

        st.subheader("Create New Account")

        with st.form("register_form"):

            new_username = st.text_input(
                "Create Username",
                key="register_username"
            )

            new_password = st.text_input(
                "Create Password",
                type="password",
                key="register_password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                key="confirm_password"
            )

            submitted = st.form_submit_button(
                "Register",
                use_container_width=True
            )

            if submitted:

                if not new_username.strip():

                    st.error("Please enter a username.")

                elif new_password != confirm_password:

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


# ==========================================
# LOGOUT
# ==========================================

def logout_user():

    st.session_state.authenticated = False

    st.session_state.username = ""

    st.rerun()
