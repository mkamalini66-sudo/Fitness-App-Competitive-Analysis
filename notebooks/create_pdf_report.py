
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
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

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"
IMAGE_DIR = BASE_DIR / "images"

REPORT_DIR.mkdir(exist_ok=True)
IMAGE_DIR.mkdir(exist_ok=True)

PDF_FILE = REPORT_DIR / "Fitness_App_Competitive_Analysis.pdf"

# ==========================================
# 2. LOAD DATA
# ==========================================

research = pd.read_csv(
    DATA_DIR / "verified_research.csv"
)

scorecard_file = DATA_DIR / "competitor_scorecard.csv"
social_file = DATA_DIR / "social_media_research.csv"
seo_file = REPORT_DIR / "seo_analysis_results.csv"

scorecard = (
    pd.read_csv(scorecard_file)
    if scorecard_file.exists()
    else pd.DataFrame()
)

social = (
    pd.read_csv(social_file)
    if social_file.exists()
    else pd.DataFrame()
)

seo = (
    pd.read_csv(seo_file)
    if seo_file.exists()
    else pd.DataFrame()
)

# ==========================================
# 3. CALCULATE WORKOUT COUNTS
# ==========================================

research["Workout_Count"] = research[
    "Workout_Features"
].apply(
    lambda x: len([
        item for item in str(x).split(";")
        if item.strip()
    ])
)

# ==========================================
# 4. CREATE WORKOUT CHART
# ==========================================

workout_chart = IMAGE_DIR / "pdf_workout_comparison.png"

plt.figure(figsize=(8, 4))

plt.bar(
    research["App_Name"],
    research["Workout_Count"]
)

plt.title("Workout Feature Comparison")
plt.xlabel("Fitness Applications")
plt.ylabel("Listed Workout Categories")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(workout_chart, dpi=200)
plt.close()

# ==========================================
# 5. CREATE RESEARCH STATUS CHART
# ==========================================

status_chart = IMAGE_DIR / "pdf_research_status.png"

if not scorecard.empty:

    status_counts = scorecard.pivot_table(
        index="App_Name",
        columns="Research_Status",
        values="Area",
        aggfunc="count",
        fill_value=0
    )

    status_counts.plot(
        kind="bar",
        figsize=(8, 4)
    )

    plt.title("Competitor Research Status")
    plt.xlabel("Fitness Applications")
    plt.ylabel("Number of Research Areas")
    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig(status_chart, dpi=200)
    plt.close()

# ==========================================
# 6. PDF DOCUMENT SETTINGS
# ==========================================

document = SimpleDocTemplate(
    str(PDF_FILE),
    pagesize=A4,
    rightMargin=40,
    leftMargin=40,
    topMargin=45,
    bottomMargin=45
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "ProjectTitle",
    parent=styles["Title"],
    fontSize=22,
    leading=30,
    alignment=TA_CENTER,
    spaceAfter=20
)

heading_style = ParagraphStyle(
    "SectionHeading",
    parent=styles["Heading2"],
    fontSize=15,
    leading=20,
    spaceBefore=12,
    spaceAfter=8
)

normal_style = ParagraphStyle(
    "ReportBody",
    parent=styles["BodyText"],
    fontSize=9,
    leading=14,
    spaceAfter=8
)

small_style = ParagraphStyle(
    "SmallText",
    parent=styles["BodyText"],
    fontSize=8,
    leading=11
)

# ==========================================
# 7. HELPER FUNCTIONS
# ==========================================

story = []

def add_heading(text):
    story.append(
        Paragraph(text, heading_style)
    )
    story.append(Spacer(1, 6))


def add_paragraph(text):
    story.append(
        Paragraph(str(text), normal_style)
    )


def add_table(rows, widths=None):

    table = Table(
        rows,
        colWidths=widths,
        repeatRows=1
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("LEADING", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F0F4F8")
            ]),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
        ])
    )

    story.append(table)
    story.append(Spacer(1, 12))


def add_chart(path, width=6.3 * inch):

    if path.exists():

        chart = Image(str(path))

        chart.drawWidth = width
        chart.drawHeight = width * 0.52

        story.append(chart)
        story.append(Spacer(1, 12))


# ==========================================
# 8. TITLE PAGE
# ==========================================

story.append(Spacer(1, 100))

story.append(
    Paragraph(
        "DIGITAL COMPETITIVE ANALYSIS",
        title_style
    )
)

story.append(
    Paragraph(
        "A Comparative Study of Fitness Applications",
        ParagraphStyle(
            "Subtitle",
            parent=styles["Heading2"],
            alignment=TA_CENTER,
            fontSize=15
        )
    )
)

story.append(Spacer(1, 30))

story.append(
    Paragraph(
        "<b>Applications:</b> Nike Training Club and Freeletics",
        ParagraphStyle(
            "Center",
            parent=normal_style,
            alignment=TA_CENTER
        )
    )
)

story.append(
    Paragraph(
        f"<b>Report Date:</b> {date.today()}",
        ParagraphStyle(
            "CenterDate",
            parent=normal_style,
            alignment=TA_CENTER
        )
    )
)

story.append(Spacer(1, 150))

story.append(
    Paragraph(
        "Academic Project Report",
        ParagraphStyle(
            "FooterTitle",
            parent=normal_style,
            alignment=TA_CENTER
        )
    )
)

story.append(PageBreak())

# ==========================================
# 9. ABSTRACT
# ==========================================

add_heading("1. Abstract")

add_paragraph(
    "This project presents a comparative analysis of "
    "Nike Training Club and Freeletics. The study examines "
    "workout features, personalization, website SEO information, "
    "social media presence, strengths and limitations. "
    "Python-based tools are used for data processing, analysis "
    "and visualization. A Streamlit dashboard is also developed "
    "to present the research interactively."
)

# ==========================================
# 10. OBJECTIVES
# ==========================================

add_heading("2. Project Objectives")

objectives = [
    "Compare the workout features of both applications.",
    "Study personalization and training options.",
    "Examine subscription information.",
    "Analyze website SEO elements.",
    "Research official social media accounts.",
    "Identify strengths and limitations.",
    "Present the findings through charts and a dashboard."
]

for item in objectives:
    add_paragraph("• " + item)

# ==========================================
# 11. TECHNOLOGIES
# ==========================================

add_heading("3. Technologies Used")

technology_rows = [
    ["Technology", "Purpose"],
    ["Python", "Programming"],
    ["Pandas", "Data processing"],
    ["Matplotlib", "Data visualization"],
    ["Streamlit", "Interactive dashboard"],
    ["Requests", "Website data collection"],
    ["BeautifulSoup", "HTML parsing"],
    ["ReportLab", "PDF report generation"],
    ["Git and GitHub", "Version control"]
]

add_table(
    technology_rows,
    [2 * inch, 4.5 * inch]
)

# ==========================================
# 12. APPLICATION DETAILS
# ==========================================

add_heading("4. Competitor Profiles")

for _, row in research.iterrows():

    add_heading(str(row["App_Name"]))

    add_paragraph(
        f"<b>Website:</b> {row['Website']}"
    )

    add_paragraph(
        f"<b>Workout Features:</b> {row['Workout_Features']}"
    )

    add_paragraph(
        f"<b>Personalization:</b> {row['Personalization']}"
    )

    add_paragraph(
        f"<b>Content Type:</b> {row['Content_Type']}"
    )

# ==========================================
# 13. WORKOUT COMPARISON
# ==========================================

add_heading("5. Workout Feature Comparison")

workout_rows = [
    ["Application", "Listed Workout Categories"]
]

for _, row in research.iterrows():

    workout_rows.append([
        str(row["App_Name"]),
        str(row["Workout_Count"])
    ])

add_table(
    workout_rows,
    [4 * inch, 2.5 * inch]
)

add_chart(workout_chart)

add_paragraph(
    "Note: The counts represent the number of categories "
    "listed in the collected dataset. They do not measure "
    "overall application quality."
)

# ==========================================
# 14. SEO ANALYSIS
# ==========================================

add_heading("6. Website SEO Analysis")

if not seo.empty:

    seo_columns = [
        col for col in [
            "Application",
            "Status_Code",
            "Page_Title",
            "H1_Heading"
        ]
        if col in seo.columns
    ]

    seo_rows = [
        [str(col) for col in seo_columns]
    ]

    for _, row in seo[seo_columns].fillna("").iterrows():

        seo_rows.append([
            str(value)[:100]
            for value in row.tolist()
        ])

    add_table(seo_rows)

else:

    add_paragraph(
        "SEO research data is not available. "
        "Run the SEO analysis script to generate this section."
    )

# ==========================================
# 15. SOCIAL MEDIA ANALYSIS
# ==========================================

add_heading("7. Social Media Analysis")

if not social.empty:

    social_columns = [
        col for col in [
            "Company",
            "Platform",
            "Official_Account",
            "Status"
        ]
        if col in social.columns
    ]

    social_rows = [
        [str(col) for col in social_columns]
    ]

    for _, row in social[social_columns].fillna("").iterrows():

        social_rows.append([
            str(value)[:100]
            for value in row.tolist()
        ])

    add_table(social_rows)

else:

    add_paragraph(
        "Social media research data is not available."
    )

add_paragraph(
    "Only verified entries should be treated as confirmed. "
    "Incomplete research should not be used to claim that "
    "one application has a stronger social media presence."
)

# ==========================================
# 16. STRENGTHS AND LIMITATIONS
# ==========================================

add_heading("8. Strengths and Limitations")

if not scorecard.empty:

    columns = [
        "App_Name",
        "Area",
        "Strength",
        "Limitation",
        "Research_Status"
    ]

    score_rows = [
        [
            "Application",
            "Area",
            "Strength",
            "Limitation",
            "Status"
        ]
    ]

    for _, row in scorecard.iterrows():

        score_rows.append([
            str(row.get("App_Name", ""))[:40],
            str(row.get("Area", ""))[:40],
            str(row.get("Strength", ""))[:100],
            str(row.get("Limitation", ""))[:100],
            str(row.get("Research_Status", ""))
        ])

    add_table(
        score_rows,
        [1.1 * inch, 0.9 * inch, 1.5 * inch, 1.7 * inch, 0.8 * inch]
    )

else:

    add_paragraph(
        "Competitor scorecard data is not available."
    )

# ==========================================
# 17. RESEARCH STATUS
# ==========================================

add_heading("9. Research Progress")

if not scorecard.empty:

    status_counts = scorecard.groupby(
        ["App_Name", "Research_Status"]
    ).size().unstack(fill_value=0)

    status_rows = [
        ["Application"] + [
            str(col) for col in status_counts.columns
        ]
    ]

    for app_name, row in status_counts.iterrows():

        status_rows.append(
            [str(app_name)] + [
                str(value) for value in row.tolist()
            ]
        )

    add_table(status_rows)

    add_chart(status_chart)

# ==========================================
# 18. FINDINGS
# ==========================================

add_heading("10. Findings")

add_paragraph(
    "The research organizes the features of both applications "
    "into comparable categories. The collected data helps "
    "identify differences in workout categories, personalization, "
    "website information and research coverage."
)

add_paragraph(
    "The number of listed workout categories is not a measure "
    "of application quality. Further practical testing is needed "
    "to evaluate usability and user satisfaction."
)

# ==========================================
# 19. CONCLUSION
# ==========================================

add_heading("11. Conclusion")

add_paragraph(
    "This project demonstrates how Python can be used to "
    "collect, organize, analyze and visualize competitive "
    "research about fitness applications. The Streamlit "
    "dashboard provides an interactive view of the findings. "
    "The comparison does not establish one universally better "
    "application; the most suitable application depends on "
    "individual user requirements."
)

# ==========================================
# 20. FUTURE SCOPE
# ==========================================

add_heading("12. Future Scope")

future_scope = [
    "Conduct user surveys and usability testing.",
    "Compare subscription prices by region.",
    "Analyze app store reviews and ratings.",
    "Perform detailed SEO keyword analysis.",
    "Include more fitness applications.",
    "Study user engagement and retention."
]

for item in future_scope:
    add_paragraph("• " + item)

# ==========================================
# 21. RESEARCH SOURCES
# ==========================================

add_heading("13. Research Sources")

sources = [
    "Nike Training Club: https://www.nike.com/ntc-app",
    "Freeletics: https://www.freeletics.com/",
    "Freeletics FAQ: https://www.freeletics.com/en/faq/"
]

for source in sources:
    add_paragraph(source)

# ==========================================
# 22. LIMITATIONS
# ==========================================

add_heading("14. Limitations of the Study")

limitations = [
    "The study focuses on two fitness applications.",
    "Product information can change over time.",
    "Website scraping may not capture dynamic content.",
    "Some social media research may remain incomplete.",
    "User experience conclusions require practical testing."
]

for item in limitations:
    add_paragraph("• " + item)

# ==========================================
# 23. FOOTER
# ==========================================

def add_footer(canvas, doc):

    canvas.saveState()

    canvas.setFont("Helvetica", 8)

    canvas.drawString(
        40,
        25,
        "Fitness Application Competitive Analysis"
    )

    canvas.drawRightString(
        A4[0] - 40,
        25,
        f"Page {doc.page}"
    )

    canvas.restoreState()

# ==========================================
# 24. GENERATE PDF
# ==========================================

document.build(
    story,
    onFirstPage=add_footer,
    onLaterPages=add_footer
)

print("\n====================================")
print(" PDF REPORT GENERATED SUCCESSFULLY")
print("====================================")

print("PDF Location:")
print(PDF_FILE)

print("\nProject:", "Nike Training Club vs Freeletics")
print("Total Applications:", len(research))

print("\nPDF REPORT COMPLETED!")
