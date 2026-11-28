# AppPulse
### Mobile App Review Intelligence & Competitor Analysis

<p align="center">
<<<<<<< HEAD
  <img src="assets/favicon.png" alt="AppPulse Logo" width="105">
</p>

<p align="center">
  An interactive platform for analyzing Google Play reviews, detecting critical complaints, comparing competitors, and generating AI-assisted product insights.
=======
  <img src="assets/App.jpeg" alt="AppPulse application interface" width="100%">
>>>>>>> 9fcbc2ad047012319600cc1afb983d89b684d5c1
</p>

<p align="center">
  <a href="https://apppulse-eeappulxnmyqserz3reaqmg.streamlit.app/">
    <strong>🚀 Live Demo</strong>
  </a>
  &nbsp; | &nbsp;
  <a href="https://github.com/Eman-Hjazi/AppPulse">
    <strong>💻 GitHub Repository</strong>
  </a>
</p>

---

## Application Preview

<p align="center">
  <img src="assets/App.jpeg" alt="AppPulse Application Interface" width="100%">
</p>

---

## Screenshots

### Model Comparison & Competitor Dashboard

This section will showcase model benchmarking results, performance metrics, and competitor analysis charts.

<p align="center">
  <img src="assets/model-comparison-dashboard.jpeg"
       alt="AppPulse Model Comparison and Competitor Dashboard"
       width="100%">
</p>

### AI Executive Report

This section will showcase the Arabic AI-generated executive report, including competitor insights and development recommendations.

<p align="center">
  <img src="assets/gemini-executive-report.jpeg"
       alt="AppPulse AI Executive Report"
       width="100%">
</p>

---

## Overview

AppPulse is a Streamlit-based analytical platform developed to help mobile app teams understand user feedback and compare their application's performance with selected competitors.

The platform collects available Google Play reviews, processes review text, extracts numerical features, and applies machine learning models to estimate the likelihood of critical complaints.

It also provides competitor performance dashboards and an AI-assisted executive report to help translate review data into practical development priorities.

AppPulse was developed as a final project for a Data Science and AI Applications training track.

## Key Features

### 1. Live App Search & Competitor Selection
- Search for mobile applications directly through Google Play.
- Select one primary application and 2–4 competitors.
- Specify the number of reviews to collect for each application.

### 2. Review Collection & Data Processing
- Collect available recent Google Play reviews.
- Combine reviews from selected applications into one dataset.
- Clean review text and prepare the data for analysis.

### 3. Feature Engineering
Extract numerical features from each review:
- Comment length.
- Number of exclamation marks.
- Helpful review votes.
- Critical keyword count.
- Review posting hour.

The target variable is defined as:
- `is_critical = 1` for reviews with a rating of 2 stars or below.
- `is_critical = 0` for reviews with a rating above 2 stars.

### 4. Machine Learning Benchmarking
- Train and compare Logistic Regression and Random Forest classifiers.
- Evaluate models using Accuracy, Precision, Recall, and Confusion Matrix.
- Automatically select the model with the highest Recall for critical complaint detection.

### 5. Competitor Dashboard
- Display application performance metrics.
- Compare average ratings.
- Compare critical review rates across selected applications.

### 6. Live Triage
- Submit a new review through an interactive form.
- Apply the same feature engineering process used during training.
- Predict the review class and estimate its critical-class probability using `predict_proba`.

### 7. AI Executive Report
- Use Google Gemini to analyze application comparison data and selected critical review samples.
- Generate an Arabic executive report.
- Summarize reported issues and suggest development priorities.
- Display the report with right-to-left (RTL) formatting.

### 8. Data Export
- Download the executive report as a TXT file.
- Download the collected and processed review dataset as a CSV file.

## Project Workflow

```text
Google Play App Search
        |
        v
Primary App & Competitor Selection
        |
        v
Review Collection
        |
        v
Data Cleaning & Feature Engineering
        |
        v
Critical Review Labeling
        |
        v
Machine Learning Benchmarking
        |
        v
Recall-Based Model Selection
        |
        v
Competitor Dashboard & Live Triage
        |
        v
Gemini Executive Report
        |
        v
TXT / CSV Export
```

## Project Architecture

The project follows a modular structure, separating the Streamlit interface from data processing, feature engineering, modeling, analytics, and AI reporting.

```text
AppPulse/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── assets/
│   ├── App.jpeg
│   └── favicon.png
│
└── apppulse/
    ├── __init__.py
    ├── google_play.py
    ├── data_processing.py
    ├── feature_engineering.py
    ├── modeling.py
    ├── analytics.py
    └── gemini_report.py
```

## Technology Stack

- **Programming Language:** Python
- **Application Interface:** Streamlit
- **Data Processing:** Pandas, NumPy
- **Machine Learning:** Scikit-learn
- **Data Collection:** Google Play Scraper
- **AI Reporting:** Google GenAI SDK (Gemini)
- **Report Formatting:** Markdown-it-py
- **Version Control:** Git and GitHub
- **Cloud Deployment:** Streamlit Community Cloud

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/Eman-Hjazi/AppPulse.git
cd AppPulse
```

### 2. Create and activate a virtual environment

For Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install project dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Gemini API credentials

Create a local file:

`.streamlit/secrets.toml`

Add the following configuration:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
GEMINI_MODEL = "YOUR_GEMINI_MODEL"
```

Replace the placeholders with your own credentials.

**Security:** Never commit or share your API key. The local Secrets file must remain excluded from Git.

### 5. Run the application

```bash
streamlit run app.py
```

## Machine Learning Approach

The project frames critical complaint detection as a binary classification problem.

The target label is derived from the review rating:

- Critical: 1 or 2 stars.
- Non-critical: 3, 4, or 5 stars.

Two classification algorithms are benchmarked:

- Logistic Regression.
- Random Forest Classifier.

The model with the highest Recall on the evaluation split is selected for Live Triage.

Recall is emphasized because missing a critical complaint can be more costly than incorrectly flagging a non-critical review.

The selection is relative to the evaluated models and collected dataset. A higher Recall does not necessarily mean that the selected model is sufficiently reliable for production use.

## Important Notes & Limitations

AppPulse is an educational analytical prototype. Its results should be interpreted in the context of the collected data and the following limitations:

- **Review Availability:** The analysis depends on the reviews successfully retrieved from Google Play. The number of collected reviews may differ from the requested number.
- **Data Scope:** The current collection workflow uses the configured Google Play language and country settings. Results do not represent every review or every market.
- **Critical Labels:** Critical labels are derived from star ratings, not from manually verified technical incident reports.
- **Keyword Detection:** Critical keyword counting uses a predefined keyword list. Different wording, spelling variations, and languages may not be detected.
- **Model Performance:** Accuracy, Precision, Recall, and Confusion Matrix depend on the collected sample, class distribution, and evaluation split. Performance may change with new data.
- **Model Selection:** Selecting the model with the highest Recall is a comparison between the evaluated models; it does not guarantee that all critical complaints will be detected.
- **Live Triage:** Predicted probabilities are model estimates, not confirmed diagnoses or guaranteed risk scores. A human review is recommended before taking action.
- **New Review Features:** For a newly submitted review, unavailable information such as helpful votes is represented using an assumed value.
- **AI Report:** Gemini recommendations are generated from the supplied application summaries and a limited sample of critical reviews. They are suggestions based on user feedback, not confirmation of actual technical faults.
- **External Services:** Google Play data retrieval and Gemini report generation depend on external service availability and network connectivity.

AppPulse is intended for exploratory analysis, demonstration, and decision support. It should not be the sole basis for critical product or operational decisions without further validation.

## Security

- Gemini API credentials are managed through Streamlit Secrets.
- Secrets files are excluded from Git.
- API keys must never be hardcoded or committed to the repository.
- Cloud deployments should configure credentials through the platform's Secrets settings.

## Project Links

- **Live Application:** https://apppulse-eeappulxnmyqserz3reaqmg.streamlit.app/
- **Source Code:** https://github.com/Eman-Hjazi/AppPulse

## Author
By: **Eman Hjazi**

Developed as a final project for a Data Science and AI Applications training track.
<<<<<<< HEAD

**AppPulse — Turning user feedback into product insights.**
=======
>>>>>>> 9fcbc2ad047012319600cc1afb983d89b684d5c1
