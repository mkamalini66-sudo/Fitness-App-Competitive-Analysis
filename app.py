
import streamlit as st
import pandas as pd
import logging
import matplotlib.pyplot as plt

from pathlib import Path
from io import BytesIO
import config


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title=config.DASHBOARD_TITLE,
    page_icon=config.DASHBOARD_ICON,
    layout="wide"
)


# ==================================================
# LOGGING SYSTEM
# ==================================================

config.LOGS_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(config.LOGS_DIR / "dashboard.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("Dashboard started")


# ==================================================
# LOAD CSV FUNCTION
# ==================================================

def load_csv(file_path):

    try:
        if Path(file_path).exists():
            return pd.read_csv(file_path)

        return pd.DataFrame()

    except Exception as error:
        logging.error(f"CSV loading error: {error}")
        return pd.DataFrame()


# ==================================================
# LOAD PROJECT DATA
# ==================================================

fitness_df = load_csv(config.FITNESS_DATA)

verified_df = load_csv(config.VERIFIED_DATA)

social_df = load_csv(config.SOCIAL_DATA)

scorecard_df = load_csv(config.SCORECARD_DATA)

seo_df = load_csv(
    config.REPORTS_DIR / "seo_analysis_results.csv"
)

validation_df = load_csv(
    config.REPORTS_DIR / "data_validation_report.csv"
)


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def get_workouts(value):

    if pd.isna(value):
        return []

    return [
        item.strip()
        for item in str(value).split(";")
        if item.strip()
    ]


def get_workout_count(value):

    return len(get_workouts(value))


# ==================================================
# DASHBOARD HEADER
# ==================================================

st.title("💪 Fitness App Competitive Analysis")

st.write(
    "A comparative study of Nike Training Club and Freeletics."
)

st.caption(
    "Python | Pandas | Streamlit | Data Analytics"
)

st.divider()


# ==================================================
# CHECK MAIN DATA
# ==================================================

if fitness_df.empty:

    st.error("Fitness application data not found.")

    st.info("Please check data/fitness_apps.csv")

    st.stop()


# ==================================================
# SEARCH AND FILTER
# ==================================================

st.header("🔎 Search & Filter Applications")

col1, col2 = st.columns(2)

with col1:

    search_text = st.text_input(
        "Search Application",
        placeholder="Nike or Freeletics"
    )

with col2:

    if "Category" in fitness_df.columns:

        categories = sorted(
            fitness_df["Category"]
            .dropna()
            .unique()
            .tolist()
        )

        selected_categories = st.multiselect(
            "Filter by Category",
            options=categories,
            default=categories
        )

    else:

        selected_categories = []


filtered_df = fitness_df.copy()

if search_text:

    search_mask = filtered_df.astype(str).apply(
        lambda column: column.str.contains(
            search_text,
            case=False,
            na=False
        )
    ).any(axis=1)

    filtered_df = filtered_df[search_mask]


if "Category" in filtered_df.columns:

    filtered_df = filtered_df[
        filtered_df["Category"].isin(selected_categories)
    ]


st.success(
    f"Found {len(filtered_df)} application(s)."
)

if filtered_df.empty:

    st.warning("No matching applications found.")

else:

    st.dataframe(
        filtered_df,
        width="stretch",
        hide_index=True
    )

st.divider()


# ==================================================
# PROJECT OVERVIEW
# ==================================================

st.header("📊 Project Overview")

total_apps = len(fitness_df)

if "Workout_Types" in fitness_df.columns:

    total_workouts = sum(
        get_workout_count(value)
        for value in fitness_df["Workout_Types"]
    )

else:

    total_workouts = 0


col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Applications",
    total_apps
)

col2.metric(
    "Workout Categories Listed",
    total_workouts
)

col3.metric(
    "Filtered Applications",
    len(filtered_df)
)

st.divider()


# ==================================================
# APPLICATION COMPARISON
# ==================================================

st.header("⚖️ Application Comparison Summary")

required_columns = [
    "App_Name",
    "Subscription",
    "Workout_Types"
]

comparison_df = pd.DataFrame()

if all(
    column in fitness_df.columns
    for column in required_columns
):

    comparison_df = fitness_df[
        required_columns
    ].copy()

    comparison_df["Workout Category Count"] = (
        comparison_df["Workout_Types"].apply(
            get_workout_count
        )
    )

    comparison_df["Workout Categories"] = (
        comparison_df["Workout_Types"].apply(
            lambda value: ", ".join(get_workouts(value))
        )
    )

    st.dataframe(
        comparison_df[
            [
                "App_Name",
                "Subscription",
                "Workout Category Count",
                "Workout Categories"
            ]
        ],
        width="stretch",
        hide_index=True
    )

else:

    st.warning("Comparison columns are missing.")


st.divider()


# ==================================================
# WORKOUT COMPARISON CHART
# ==================================================

st.header("🏋️ Workout Feature Comparison")

if not comparison_df.empty:

    chart_df = comparison_df[
        ["App_Name", "Workout Category Count"]
    ].set_index("App_Name")

    st.bar_chart(chart_df)

    st.caption(
        "Category counts are based on the project dataset. "
        "They do not measure workout quality."
    )


st.divider()


# ==================================================
# AUTOMATIC PROJECT INSIGHTS
# ==================================================

st.header("💡 Automatic Project Insights")

if not comparison_df.empty:

    for _, row in comparison_df.iterrows():

        st.subheader(f"📱 {row['App_Name']}")

        st.write(
            f"Subscription: {row['Subscription']}"
        )

        st.write(
            f"Workout categories: "
            f"{row['Workout Category Count']}"
        )

        st.write(
            f"Available workouts: "
            f"{row['Workout Categories']}"
        )


    if len(comparison_df) >= 2:

        first = comparison_df.iloc[0]

        second = comparison_df.iloc[1]

        first_count = first["Workout Category Count"]

        second_count = second["Workout Category Count"]

        st.subheader("📌 Comparison Finding")

        if first_count > second_count:

            st.info(
                f"{first['App_Name']} has more listed "
                "workout categories in this dataset."
            )

        elif second_count > first_count:

            st.info(
                f"{second['App_Name']} has more listed "
                "workout categories in this dataset."
            )

        else:

            st.info(
                "Both applications have the same number "
                "of listed workout categories."
            )


st.divider()


# ==================================================
# VERIFIED RESEARCH
# ==================================================

st.header("✅ Verified Research")

if not verified_df.empty:

    st.dataframe(
        verified_df,
        width="stretch",
        hide_index=True
    )

else:

    st.info("Verified research data is unavailable.")


st.divider()


# ==================================================
# SOCIAL MEDIA RESEARCH
# ==================================================

st.header("📱 Social Media Research")

if not social_df.empty:

    st.dataframe(
        social_df,
        width="stretch",
        hide_index=True
    )

    if "Status" in social_df.columns:

        status_counts = (
            social_df["Status"]
            .fillna("Unknown")
            .value_counts()
        )

        st.subheader("Research Status")

        st.bar_chart(status_counts)

else:

    st.info("Social media research is unavailable.")


st.divider()


# ==================================================
# COMPETITOR SCORECARD
# ==================================================

st.header("📋 Competitor Scorecard")

if not scorecard_df.empty:

    st.dataframe(
        scorecard_df,
        width="stretch",
        hide_index=True
    )

else:

    st.info("Competitor scorecard is unavailable.")


st.divider()


# ==================================================
# SEO ANALYSIS
# ==================================================

st.header("🌐 SEO Analysis")

if not seo_df.empty:

    st.dataframe(
        seo_df,
        width="stretch",
        hide_index=True
    )

else:

    st.info("SEO analysis report is unavailable.")


st.divider()


# ==================================================
# DATA VALIDATION
# ==================================================

st.header("🧪 Data Validation Report")

if not validation_df.empty:

    st.dataframe(
        validation_df,
        width="stretch",
        hide_index=True
    )

else:

    st.info("Data validation report is unavailable.")


st.divider()


# ==================================================
# EXCEL REPORT DOWNLOAD
# ==================================================

st.header("📊 Download Excel Report")


def create_excel_report():

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        fitness_df.to_excel(
            writer,
            sheet_name="Fitness Applications",
            index=False
        )

        if not verified_df.empty:

            verified_df.to_excel(
                writer,
                sheet_name="Verified Research",
                index=False
            )

        if not social_df.empty:

            social_df.to_excel(
                writer,
                sheet_name="Social Media",
                index=False
            )

        if not scorecard_df.empty:

            scorecard_df.to_excel(
                writer,
                sheet_name="Scorecard",
                index=False
            )

        if not seo_df.empty:

            seo_df.to_excel(
                writer,
                sheet_name="SEO Analysis",
                index=False
            )

        if not validation_df.empty:

            validation_df.to_excel(
                writer,
                sheet_name="Data Validation",
                index=False
            )

        if not comparison_df.empty:

            comparison_df.to_excel(
                writer,
                sheet_name="Comparison Summary",
                index=False
            )

    output.seek(0)

    return output.getvalue()


try:

    excel_data = create_excel_report()

    st.download_button(
        label="📥 Download Excel Report",
        data=excel_data,
        file_name="Fitness_App_Competitive_Analysis.xlsx",
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

except Exception as error:

    st.error(f"Excel report error: {error}")

    logging.error(f"Excel report error: {error}")


st.divider()


# ==================================================
# DOWNLOAD CHART AS PNG
# ==================================================

st.header("📈 Download Comparison Chart")


def create_workout_chart():

    if comparison_df.empty:

        return None

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.bar(
        comparison_df["App_Name"],
        comparison_df["Workout Category Count"]
    )

    ax.set_title(
        "Fitness Application Workout Comparison"
    )

    ax.set_xlabel("Applications")

    ax.set_ylabel("Workout Categories")

    ax.grid(
        axis="y",
        alpha=0.3
    )

    fig.tight_layout()

    image_buffer = BytesIO()

    fig.savefig(
        image_buffer,
        format="png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    image_buffer.seek(0)

    return image_buffer.getvalue()


try:

    chart_image = create_workout_chart()

    if chart_image:

        st.image(
            chart_image,
            caption="Workout Category Comparison",
            width="stretch"
        )

        st.download_button(
            label="📥 Download Chart as PNG",
            data=chart_image,
            file_name="fitness_workout_comparison.png",
            mime="image/png"
        )

    else:

        st.info("Chart data is unavailable.")

except Exception as error:

    st.error(f"Chart generation failed: {error}")

    logging.error(f"Chart generation error: {error}")


st.divider()


# ==================================================
# PDF REPORT DOWNLOAD
# ==================================================

st.header("📄 Download PDF Report")

pdf_path = config.PDF_REPORT

if pdf_path.exists():

    with open(pdf_path, "rb") as pdf_file:

        st.download_button(
            label="📥 Download PDF Report",
            data=pdf_file,
            file_name="Fitness_App_Competitive_Analysis.pdf",
            mime="application/pdf"
        )

else:

    st.warning(
        "PDF report not found. "
        "Run notebooks/create_pdf_report.py first."
    )


st.divider()


# ==================================================
# PROJECT INFORMATION
# ==================================================

st.header("ℹ️ Project Information")

st.write(
    f"Project: {config.PROJECT_NAME}"
)

st.write(
    f"Version: {config.PROJECT_VERSION}"
)

st.write(
    f"Author: {config.PROJECT_AUTHOR}"
)

st.success("Dashboard loaded successfully!")

logging.info("Dashboard loaded successfully")
