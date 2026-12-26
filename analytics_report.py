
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
    Image
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
IMAGES_DIR = BASE_DIR / "images"

REPORTS_DIR.mkdir(exist_ok=True)
IMAGES_DIR.mkdir(exist_ok=True)

PDF_PATH = REPORTS_DIR / "analytics_report.pdf"


def load_data(filename):
    file_path = DATA_DIR / filename

    if file_path.exists():
        try:
            return pd.read_csv(file_path)
        except Exception:
            return pd.DataFrame()

    return pd.DataFrame()


def generate_pdf_report():
    styles = getSampleStyleSheet()
    story = []

    users = load_data("users.csv")
    activities = load_data("activity_logs.csv")
    research = load_data("competitor_scorecard.csv")

    story.append(
        Paragraph("Fitness App Competitive Analysis", styles["Title"])
    )
    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Automated Analytics Report",
            styles["Heading2"]
        )
    )
    story.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            styles["Normal"]
        )
    )
    story.append(Spacer(1, 20))

    datasets = [
        ("User Records", users),
        ("Activity Records", activities),
        ("Research Records", research)
    ]

    for title, dataframe in datasets:
        story.append(Paragraph(title, styles["Heading2"]))
        story.append(
            Paragraph(
                f"Total records: {len(dataframe)}",
                styles["Normal"]
            )
        )
        story.append(Spacer(1, 10))

        if not dataframe.empty:
            preview = dataframe.head(10).fillna("")
            table_data = [
                [str(column) for column in preview.columns]
            ]

            for row in preview.values.tolist():
                table_data.append([str(value) for value in row])

            table = Table(table_data, repeatRows=1)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.whitesmoke, colors.lightgrey])
            ]))

            story.append(table)
        else:
            story.append(
                Paragraph("No data available.", styles["Normal"])
            )

        story.append(Spacer(1, 20))

    document = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    document.build(story)

    return str(PDF_PATH)


if __name__ == "__main__":
    print("Generating analytics PDF...")
    result = generate_pdf_report()
    print("PDF report generated:", result)
