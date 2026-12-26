
# Digital Competitive Analysis of Fitness Applications

## A Comparative Study of Nike Training Club and Freeletics

### Project Overview
This project is a Python-based web application developed using Streamlit to perform digital competitive analysis of two popular fitness applications: Nike Training Club and Freeletics.

The application helps users explore fitness application features, compare workout categories, analyze competitor strengths, track research activities, and generate analytical reports.

## Objectives
- Compare Nike Training Club and Freeletics.
- Analyze workout categories and application features.
- Study subscription models and digital presence.
- Track research activities.
- Generate analytical reports.
- Provide a secure dashboard with user authentication.
- Support automated project backups.

## Technologies Used
- Python
- Streamlit
- Pandas
- Matplotlib
- Plotly
- SQLite / CSV file handling
- Git and GitHub
- HTML and BeautifulSoup
- ReportLab

## Key Features

### 1. User Authentication
- User registration and login
- Password protection
- Profile management
- Change password
- Admin and user roles

### 2. Competitive Analysis
- Fitness application comparison
- Workout category analysis
- Competitor scorecard
- Strength comparison
- Data visualization

### 3. Research Management
- Research tracker
- Social media research
- SEO analysis
- Research activity history

### 4. Analytics and Reports
- Dashboard analytics
- Charts and visualizations
- PDF report generation
- Research summaries

### 5. Backup Management
- Manual project backup
- Backup history
- Backup restore
- Automated daily and weekly backup scheduling
- Old backup cleanup

## Project Structure

```text
Fitness_App_Competitive_Analysis/
│
├── app.py
├── config.py
├── auth.py
├── research_tracker.py
├── activity_tracker.py
├── notifications.py
├── analytics.py
├── analytics_report.py
├── backup_manager.py
├── backup_scheduler.py
│
├── data/
├── notebooks/
├── reports/
├── images/
├── logs/
├── backups/
│
├── README.md
└── requirements.txt
```

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/mkamalini66-sudo/Fitness-App-Competitive-Analysis.git
```

### Step 2: Open the Project Folder

```bash
cd Fitness-App-Competitive-Analysis
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python -m streamlit run app.py
```

## Automated Backup Scheduler

To start the backup scheduler manually:

```bash
python backup_scheduler.py --run
```

Keep the scheduler process running for scheduled backups. Windows Task Scheduler can be configured to launch it automatically when the user logs in.

## Project Outcome

The project provides an interactive platform for comparing fitness applications, managing competitor research, visualizing analytical results, generating reports, and maintaining project backups.

## Future Enhancements
- Live competitor data integration
- Advanced machine learning analysis
- More fitness application comparisons
- Cloud database integration
- Improved analytics and visualizations

## Author

**Kamalini M**

BE Computer Science and Engineering

## GitHub Repository

https://github.com/mkamalini66-sudo/Fitness-App-Competitive-Analysis
