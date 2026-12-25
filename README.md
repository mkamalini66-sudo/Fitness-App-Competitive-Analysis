
# Digital Competitive Analysis of Fitness Applications

### A Comparative Study of Nike Training Club and Freeletics

## Project Overview

This project analyzes and compares two fitness applications:
- Nike Training Club
- Freeletics

The project focuses on workout features, personalization, subscription models, SEO factors, social media presence, strengths, and limitations.

A Python-based analysis system and interactive Streamlit dashboard are developed to present the research findings.

## Objectives

- Compare fitness application features.
- Analyze workout categories.
- Study personalization and subscription models.
- Perform basic SEO analysis.
- Research official social media presence.
- Identify strengths and limitations.
- Present findings through charts and a dashboard.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data analysis |
| Pandas | Data processing |
| Matplotlib | Data visualization |
| Streamlit | Interactive dashboard |
| BeautifulSoup | Website analysis |
| Requests | Fetch webpage content |
| ReportLab | PDF report generation |
| Git & GitHub | Version control |

## Project Structure

```text
Fitness_App_Competitive_Analysis/
│
├── app.py
├── README.md
├── requirements.txt
│
├── data/
│   ├── fitness_apps.csv
│   ├── verified_research.csv
│   ├── social_media_research.csv
│   └── competitor_scorecard.csv
│
├── notebooks/
│   ├── project_intro.py
│   ├── data_analysis.py
│   ├── comparison_chart.py
│   ├── verified_analysis.py
│   ├── seo_analysis.py
│   ├── social_media_analysis.py
│   ├── social_research_analysis.py
│   ├── competitor_scorecard.py
│   ├── strengths_comparison.py
│   ├── final_report.py
│   └── create_pdf_report.py
│
├── reports/
│   ├── competitor_analysis.md
│   ├── seo_analysis_results.csv
│   ├── verified_social_media_results.csv
│   ├── competitor_research_summary.csv
│   ├── final_competitor_analysis_report.md
│   └── Fitness_App_Competitive_Analysis.pdf
│
└── images/
    ├── fitness_comparison.png
    ├── verified_workout_comparison.png
    ├── verified_social_media.png
    ├── competitor_research_status.png
    └── workout_feature_comparison.png
```

## Key Features

1. Fitness application data analysis.
2. Workout feature comparison.
3. Website SEO analysis.
4. Social media research.
5. Competitor strengths and limitations.
6. Interactive Streamlit dashboard.
7. CSV report downloads.
8. PDF project report.

## Installation

Clone the repository:

```bash
git clone https://github.com/mkamalini66-sudo/Fitness-App-Competitive-Analysis.git
```

Open the project folder:

```bash
cd Fitness-App-Competitive-Analysis
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the Project

Start the Streamlit dashboard:

```bash
python -m streamlit run app.py
```

Open the local URL shown in the terminal:

```text
http://localhost:8501
```

## Run Individual Analysis Scripts

```bash
python notebooks/data_analysis.py
python notebooks/verified_analysis.py
python notebooks/seo_analysis.py
python notebooks/social_research_analysis.py
python notebooks/competitor_scorecard.py
python notebooks/strengths_comparison.py
python notebooks/final_report.py
python notebooks/create_pdf_report.py
```

## Output

The project generates:
- Data analysis results.
- Workout comparison charts.
- SEO analysis CSV.
- Social media research results.
- Competitor scorecard.
- Final Markdown report.
- PDF report.
- Interactive dashboard.

## Applications Studied

### Nike Training Club
Official website: https://www.nike.com/ntc-app

### Freeletics
Official website: https://www.freeletics.com/

## Limitations

- Some social media account information is still pending verification.
- SEO results depend on the webpage response and may not capture all dynamic content.
- Some findings require further user testing.
- Research findings should be interpreted using the listed evidence and research status.

## Future Enhancements

- Add more fitness applications.
- Verify remaining social media accounts.
- Include user reviews and ratings.
- Add more advanced data visualizations.
- Improve the dashboard with additional filters.
- Conduct user experience testing.

## Author

**Kamalini M**

BE Computer Science and Engineering

## Disclaimer

This project is developed for academic and educational purposes. Research findings are based on the sources listed in the project data and reports.
