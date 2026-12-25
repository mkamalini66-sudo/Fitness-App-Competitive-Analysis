
import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date

import config


# ==========================================
# RESEARCH TRACKER CONFIGURATION
# ==========================================

TRACKER_FILE = config.DATA_DIR / "research_tracker.csv"

TRACKER_COLUMNS = [
    "App_Name",
    "Research_Area",
    "Research_Status",
    "Research_Date",
    "Notes"
]


# ==========================================
# LOAD TRACKING DATA
# ==========================================

def load_tracker():

    if TRACKER_FILE.exists():

        try:
            df = pd.read_csv(TRACKER_FILE)

            for column in TRACKER_COLUMNS:
                if column not in df.columns:
                    df[column] = ""

            return df[TRACKER_COLUMNS]

        except Exception:
            return pd.DataFrame(columns=TRACKER_COLUMNS)

    return pd.DataFrame(columns=TRACKER_COLUMNS)


# ==========================================
# SAVE TRACKING DATA
# ==========================================

def save_tracker(df):

    TRACKER_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        TRACKER_FILE,
        index=False
    )


# ==========================================
# TRACKER DASHBOARD
# ==========================================

def show_research_tracker():

    st.header("🗂️ Research Tracking System")

    df = load_tracker()

    st.write(
        "Track your competitor research activities."
    )

    # --------------------------------------
    # ADD NEW RESEARCH
    # --------------------------------------

    st.subheader("➕ Add Research Record")

    with st.form("research_form"):

        app_name = st.selectbox(
            "Application",
            [
                "Nike Training Club",
                "Freeletics"
            ]
        )

        research_area = st.selectbox(
            "Research Area",
            [
                "Workout Features",
                "Subscription",
                "Social Media",
                "SEO Analysis",
                "User Experience",
                "Competitor Strengths",
                "Competitor Limitations"
            ]
        )

        research_status = st.selectbox(
            "Research Status",
            [
                "Pending",
                "In Progress",
                "Completed"
            ]
        )

        research_date = st.date_input(
            "Research Date",
            value=date.today()
        )

        notes = st.text_area(
            "Research Notes",
            placeholder="Enter your research findings..."
        )

        submitted = st.form_submit_button(
            "Save Research Record"
        )

        if submitted:

            new_record = pd.DataFrame([
                {
                    "App_Name": app_name,
                    "Research_Area": research_area,
                    "Research_Status": research_status,
                    "Research_Date": str(research_date),
                    "Notes": notes
                }
            ])

            df = pd.concat(
                [df, new_record],
                ignore_index=True
            )

            save_tracker(df)

            st.success("Research record saved!")

            st.rerun()

    st.divider()

    # --------------------------------------
    # RESEARCH STATISTICS
    # --------------------------------------

    st.subheader("📊 Research Progress")

    total = len(df)

    completed = (
        (df["Research_Status"] == "Completed").sum()
        if total > 0 else 0
    )

    pending = (
        (df["Research_Status"] == "Pending").sum()
        if total > 0 else 0
    )

    in_progress = (
        (df["Research_Status"] == "In Progress").sum()
        if total > 0 else 0
    )

    percentage = (
        completed / total * 100
        if total > 0 else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Records", total)
    col2.metric("Completed", completed)
    col3.metric("In Progress", in_progress)
    col4.metric("Pending", pending)

    st.write(
        f"Overall Completion: {percentage:.1f}%"
    )

    st.progress(percentage / 100)

    st.divider()

    # --------------------------------------
    # VIEW RESEARCH RECORDS
    # --------------------------------------

    st.subheader("📋 Research Records")

    if not df.empty:

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )

        # ----------------------------------
        # FILTER RECORDS
        # ----------------------------------

        selected_status = st.selectbox(
            "Filter by Status",
            [
                "All",
                "Pending",
                "In Progress",
                "Completed"
            ]
        )

        if selected_status != "All":

            filtered = df[
                df["Research_Status"] == selected_status
            ]

        else:

            filtered = df

        st.dataframe(
            filtered,
            width="stretch",
            hide_index=True
        )

        # ----------------------------------
        # DELETE RECORD
        # ----------------------------------

        st.subheader("🗑️ Delete Research Record")

        record_index = st.selectbox(
            "Select record to delete",
            options=list(range(len(df))),
            format_func=lambda i: (
                f"{i + 1}. {df.iloc[i]['App_Name']} - "
                f"{df.iloc[i]['Research_Area']}"
            )
        )

        if st.button("Delete Selected Record"):

            df = df.drop(
                index=record_index
            ).reset_index(drop=True)

            save_tracker(df)

            st.success("Record deleted successfully!")

            st.rerun()

        # ----------------------------------
        # DOWNLOAD CSV
        # ----------------------------------

        csv_data = df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "📥 Download Research Records",
            data=csv_data,
            file_name="research_tracking_report.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No research records available. "
            "Add your first research record above."
        )


# ==========================================
# RUN TRACKER
# ==========================================

if __name__ == "__main__":

    st.set_page_config(
        page_title="Research Tracker",
        page_icon="🗂️",
        layout="wide"
    )

    show_research_tracker()
