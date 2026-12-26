
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak
)

import config


# ==================================================
# FILE PATHS
# ==================================================

REPORTS_DIR = config.REPORTS_DIR
DATA_DIR = config.DATA_DIR
IMAGES_DIR = config.IMAGES_DIR

PDF_PATH = (
    REPORTS_DIR / "Fitness_App_Analytics_Report.pdf"
)

REPORTS_DIR.mkdir(parents=True, exist_ok=True)
IMAGES_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# LOAD CSV FILE
# ==================================================

def load_data(file_path):

    path = Path(file_path)

    if not path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(path)

    except Exception:
        return pd.DataFrame()


# ==================================================
# FORMAT TABLE DATA
# ==================================================

def dataframe_to_table(df, max_rows=10):

    if df.empty:
        return [["Information"], ["No data available"]]

    display_df = df.head(max_rows).fillna("")

    headers = [
        str(column)
        for column in display_df.columns
    ]

    rows = [
        [
            str(value)
            for value in row
        ]
        for row in display_df.values.tolist()
    ]

    return [headers] + rows


# ==================================================
# CREATE USER ROLE CHART
# ==================================================

def create_user_chart(users):

    chart_path = IMAGES_DIR / "analytics_user_chart.png"

    if users.empty or "Role" not in users.columns:
        return None

    role_counts = users["Role"].fillna(
        "User"
    ).value_counts()

    if role_counts.empty:
        return None

    plt.figure(figsize=(7, 4))

    role_counts.plot(
        kind="bar",
        title="User Role Distribution"
    )

    plt.xlabel("Role")
    plt.ylabel("Number of Users")

    plt.tight_layout()
    plt.savefig(chart_path, dpi=150)
    plt.close()

    return chart_path


# ==================================================
# CREATE ACTIVITY CHART
# ==================================================

def create_activity_chart(activities):

    chart_path = IMAGES_DIR / "analytics_activity_chart.png"

    if activities.empty or "Activity" not in activities.columns:
        return None

    activity_counts = activities[
        "Activity"
    ].fillna("Unknown").value_counts().head(10)

    if activity_counts.empty:
        return None

    plt.figure(figsize=(8, 4))

    activity_counts.plot(
        kind="bar",
        title="Top User Activities"
    )

    plt.xlabel("Activity")
    plt.ylabel("Count")

    plt.xticks(rotation=30, ha="right")

    plt.tight_layout()
    plt.savefig(chart_path, dpi=150)
    plt.close()

    return chart_path


# ==================================================
# GENERATE PDF REPORT
# ==================================================

def generate_pdf_report():

    users = load_data(
        DATA_DIR / "users.csv"
    )

    activities = load_data(
        DATA_DIR / "activity_logs.csv"
    )

    notifications = load_data(
        DATA_DIR / "notifications.csv"
    )

    fitness_apps = load_data(
        config.FITNESS_DATA
    )

    # ----------------------------------------------
    # CALCULATE STATISTICS
    # ----------------------------------------------

    total_users = len(users)

    total_activities = len(activities)

    total_notifications = len(notifications)

    total_apps = len(fitness_apps)

    if (
        not notifications.empty
        and "Is_Read" in notifications.columns
    ):

        unread_notifications = (
            notifications["Is_Read"]
            .astype(str)
            .str.lower()
            .isin(["false", "0", "no"])
            .sum()
        )

    else:

        unread_notifications = 0

    # ----------------------------------------------
    # CREATE CHARTS
    # ----------------------------------------------

    user_chart = create_user_chart(users)

    activity_chart = create_activity_chart(activities)

    # ----------------------------------------------
    # PDF DOCUMENT
    # ----------------------------------------------

    document = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    story = []

    # ----------------------------------------------
    # TITLE
    # ----------------------------------------------

    story.append(
        Paragraph(
            "Fitness App Competitive Analysis",
            styles["Title"]
        )
    )

    story.append(
        Paragraph(
            "Automated Dashboard Analytics Report",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            f"Generated On: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 20))

    # ----------------------------------------------
    # PROJECT SUMMARY
    # ----------------------------------------------

    story.append(
        Paragraph(
            "1. Project Summary",
            styles["Heading1"]
        )
    )

    summary_data = [

        ["Metric", "Total"],

        ["Registered Users", str(total_users)],

        ["User Activities", str(total_activities)],

        ["Notifications", str(total_notifications)],

        ["Unread Notifications", str(unread_notifications)],

        ["Fitness Applications", str(total_apps)]

    ]

    summary_table = Table(
        summary_data,
        colWidths=[280, 150]
    )

    summary_table.setStyle(
        TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),

            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

            ("ALIGN", (0, 0), (-1, -1), "LEFT"),

            ("PADDING", (0, 0), (-1, -1), 8)

        ])
    )

    story.append(summary_table)

    story.append(Spacer(1, 20))

    # ----------------------------------------------
    # USER INFORMATION
    # ----------------------------------------------

    story.append(
        Paragraph(
            "2. User Information",
            styles["Heading1"]
        )
    )

    if not users.empty:

        safe_users = users.drop(
            columns=[
                "Salt",
                "Password_Hash"
            ],
            errors="ignore"
        )

        user_table = Table(
            dataframe_to_table(safe_users),
            repeatRows=1
        )

        user_table.setStyle(
            TableStyle([

                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),

                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

                ("FONTSIZE", (0, 0), (-1, -1), 7),

                ("VALIGN", (0, 0), (-1, -1), "TOP")

            ])
        )

        story.append(user_table)

    else:

        story.append(
            Paragraph(
                "No user records available.",
                styles["Normal"]
            )
        )

    story.append(Spacer(1, 20))

    # ----------------------------------------------
    # USER CHART
    # ----------------------------------------------

    if user_chart and Path(user_chart).exists():

        story.append(
            Paragraph(
                "3. User Role Distribution",
                styles["Heading1"]
            )
        )

        story.append(
            Image(
                str(user_chart),
                width=6 * inch,
                height=3.2 * inch
            )
        )

        story.append(Spacer(1, 15))

    # ----------------------------------------------
    # ACTIVITY INFORMATION
    # ----------------------------------------------

    story.append(
        Paragraph(
            "4. User Activity Analysis",
            styles["Heading1"]
        )
    )

    if not activities.empty:

        activity_table = Table(
            dataframe_to_table(activities),
            repeatRows=1
        )

        activity_table.setStyle(
            TableStyle([

                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),

                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

                ("FONTSIZE", (0, 0), (-1, -1), 7),

                ("VALIGN", (0, 0), (-1, -1), "TOP")

            ])
        )

        story.append(activity_table)

    else:

        story.append(
            Paragraph(
                "No activity records available.",
                styles["Normal"]
            )
        )

    story.append(Spacer(1, 15))

    # ----------------------------------------------
    # ACTIVITY CHART
    # ----------------------------------------------

    if activity_chart and Path(activity_chart).exists():

        story.append(
            Paragraph(
                "5. Activity Chart",
                styles["Heading1"]
            )
        )

        story.append(
            Image(
                str(activity_chart),
                width=6 * inch,
                height=3.2 * inch
            )
        )

    story.append(PageBreak())

    # ----------------------------------------------
    # NOTIFICATION INFORMATION
    # ----------------------------------------------

    story.append(
        Paragraph(
            "6. Notification Analysis",
            styles["Heading1"]
        )
    )

    if not notifications.empty:

        notification_table = Table(
            dataframe_to_table(notifications),
            repeatRows=1
        )

        notification_table.setStyle(
            TableStyle([

                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),

                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

                ("FONTSIZE", (0, 0), (-1, -1), 7),

                ("VALIGN", (0, 0), (-1, -1), "TOP")

            ])
        )

        story.append(notification_table)

    else:

        story.append(
            Paragraph(
                "No notification records available.",
                styles["Normal"]
            )
        )

    story.append(Spacer(1, 20))

    # ----------------------------------------------
    # FITNESS APPLICATION INFORMATION
    # ----------------------------------------------

    story.append(
        Paragraph(
            "7. Fitness Application Comparison",
            styles["Heading1"]
        )
    )

    if not fitness_apps.empty:

        fitness_table = Table(
            dataframe_to_table(fitness_apps),
            repeatRows=1
        )

        fitness_table.setStyle(
            TableStyle([

                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),

                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

                ("FONTSIZE", (0, 0), (-1, -1), 7),

                ("VALIGN", (0, 0), (-1, -1), "TOP")

            ])
        )

        story.append(fitness_table)

    else:

        story.append(
            Paragraph(
                "No fitness application records available.",
                styles["Normal"]
            )
        )

    # ----------------------------------------------
    # CONCLUSION
    # ----------------------------------------------

    story.append(Spacer(1, 25))

    story.append(
        Paragraph(
            "8. Conclusion",
            styles["Heading1"]
        )
    )

    story.append(
        Paragraph(
            """
            This report summarizes the available project datasets,
            registered users, activity records, notifications and
            fitness application information. The report reflects
            the data currently stored in the project CSV files.
            """,
            styles["Normal"]
        )
    )

    # ----------------------------------------------
    # BUILD PDF
    # ----------------------------------------------

    document.build(story)

    return PDF_PATH


# ==================================================
# TEST
# ==================================================

if __name__ == "__main__":

    generated_file = generate_pdf_report()

    print("PDF report generated successfully!")

    print("Saved at:", generated_file)
