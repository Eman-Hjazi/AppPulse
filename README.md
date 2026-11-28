# AppPulse
### Mobile App Review Intelligence & Competitor Analysis

<p align="center">
  <img src="assets/App.jpeg" alt="AppPulse application interface" width="100%">
</p>

<p align="center">
  <a href="https://apppulse-eeappulxnmyqserz3reaqmg.streamlit.app/">
    <strong>🚀 Live Demo</strong>
  </a>
  |
  <a href="https://github.com/Eman-Hjazi/AppPulse">
    <strong>💻 GitHub Repository</strong>
  </a>
</p>

---

## Overview

AppPulse is an interactive Streamlit platform designed to analyze Google Play reviews, identify critical user complaints, and compare a primary mobile application with its competitors.

It combines data collection, feature engineering, machine learning, competitor analytics, and AI-powered reporting to transform user feedback into actionable product insights.

## Key Features

- **Live App Search:** Search Google Play and select one primary application with 2–4 competitors.
- **Review Collection:** Collect recent reviews from selected applications and combine them into a unified dataset.
- **Data Processing:** Clean review text and extract numerical features.
- **Critical Complaint Detection:** Label reviews with ratings of 2 stars or below as critical.
- **Model Benchmarking:** Compare Logistic Regression and Random Forest using Accuracy, Precision, Recall, and Confusion Matrix.
- **Automated Model Selection:** Select the classification model with the highest Recall.
- **Competitor Dashboard:** Compare average ratings and critical review rates across applications.
- **Live Triage:** Estimate the critical risk probability of a new review using `predict_proba`.
- **AI Executive Report:** Use Google Gemini to generate an Arabic comparison report and evidence-based development recommendations.
- **Data Export:** Download the executive report as TXT and collected reviews as CSV.

## Project Workflow

1. Search for a primary application and its competitors.
2. Collect and clean Google Play reviews.
3. Extract numerical features and create critical complaint labels.
4. Train and compare machine learning models.
5. Analyze competitor performance through dashboards and charts.
6. Test new reviews using the selected model.
7. Generate an AI-powered executive report and export the results.

## Technology Stack

- Python
- Streamlit
- Pandas and NumPy
- Scikit-learn
- Google Play Scraper
- Google GenAI SDK
- Markdown-it-py

## Project Structure

```text
AppPulse/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── assest/
│   └── App.jpeg
    └── favicon.png
└── apppulse/
    ├── __init__.py
    ├── google_play.py
    ├── data_processing.py
    ├── feature_engineering.py
    ├── modeling.py
    ├── analytics.py
    └── gemini_report.py
```

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/Eman-Hjazi/AppPulse.git
cd AppPulse
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Gemini API credentials

Create a file at:

`.streamlit/secrets.toml`

Add your credentials:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
GEMINI_MODEL = "YOUR_GEMINI_MODEL"
```

Never commit or share this file.

### 5. Run the application

```bash
streamlit run app.py
```

## Machine Learning Approach

The target variable is defined as:

- `is_critical = 1` for reviews with a rating of 2 stars or below.
- `is_critical = 0` for other reviews.

The application compares Logistic Regression and Random Forest and automatically selects the model with the highest Recall for critical complaint detection.

The predicted risk probability is a model estimate based on the collected review data and extracted features. It is not a confirmed technical diagnosis.

## Security

The Gemini API key is stored using Streamlit Secrets and must never be committed to the GitHub repository.

For cloud deployment, configure the required credentials in the Streamlit Community Cloud Secrets settings.

## Limitations

- Analysis depends on the reviews successfully retrieved from Google Play.
- Critical keyword detection uses a predefined keyword list.
- Model performance depends on the quality and distribution of collected reviews.
- A model selected by Recall may still miss critical complaints.
- Gemini recommendations are based on the supplied data and review samples.

## Author

Developed as a final project for a Data Science and AI Applications training track.
