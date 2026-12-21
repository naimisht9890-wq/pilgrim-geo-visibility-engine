# Pilgrim GEO Visibility Engine

An automated Generative Engine Optimization (GEO) and Answer Engine Optimization (AEO) analytics project developed for the Pilgrim AI Intern challenge.

The system collects publicly discoverable hair-care discussions, identifies recurring audience questions, generates content recommendations, and measures brand mentions in AI-generated answers.

## Problem Statement

People ask questions about hair fall, hair growth, and hair-care products across online platforms. Brands need to understand these questions and evaluate how often they appear in AI-generated answers.

This project addresses three objectives:

1. Identify recurring audience questions and pain points.
2. Generate content ideas and drafts based on those questions.
3. Measure Pilgrim's mentions against competitors in a fixed set of AI-generated answers over time.

## Features

- Discussion collection using Tavily Search API.
- Optional official Reddit collection through PRAW.
- Persistent discussion storage using Supabase.
- Duplicate prevention using unique source IDs.
- Discussion classification and human-review workflow.
- Semantic TF-IDF clustering of recurring questions.
- Export of the top question groups to CSV.
- Three Markdown content drafts.
- Gemini-powered brand mention measurement.
- Competitor comparison across six brands.
- Interactive Streamlit dashboard.
- Weekly automated execution using GitHub Actions.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Data collection | Tavily Search API |
| Database | Supabase |
| AI model | Google Gemini |
| Dashboard | Streamlit |
| Data processing | Pandas |
| Visualizations | Plotly |
| Automation | GitHub Actions |
| Version control | Git and GitHub |

## Brands Monitored

- Pilgrim
- Minimalist
- Mamaearth
- The Derma Co
- Plum
- WOW Skin Science

## Project Structure

```text
pilgrim-geo-engine/
├── app/
│   ├── components/
│   └── dashboard.py
├── src/
│   ├── ai/
│   ├── collectors/
│   ├── config/
│   ├── database/
│   └── processing/
├── data/
├── output/
│   └── content/
├── tests/
├── .github/
│   └── workflows/
│       └── weekly.yml
├── main.py
├── requirements.txt
├── README.md
└── BUILD_LOG.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/naimisht9890-wq/pilgrim-geo-visibility-engine.git
cd pilgrim-geo-visibility-engine
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
TAVILY_API_KEY=your_tavily_api_key
GEMINI_API_KEY=your_gemini_api_key
SUPABASE_URL=your_supabase_project_url
SUPABASE_SECRET_KEY=your_supabase_secret_key
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=pilgrim-geo-visibility-engine/1.0
```

Never commit `.env` or expose API keys publicly.

### 5. Run the pipeline

```bash
python main.py
```

### 6. Run the dashboard

```bash
streamlit run app/dashboard.py
```

## Output Files

### `output/questions.csv`

Contains recurring question groups with:

- group_id
- question
- mentions
- latest_date
- example_urls

### `output/share_of_voice.csv`

Contains brand mention measurements with:

- run_date
- model
- brand
- answers_mentioning
- total_questions

### `output/content/`

Contains three Markdown content drafts based on identified audience themes.

## Share of Voice Methodology

The system uses a fixed set of five hair-care questions and sends them to Gemini.

It checks the generated answers for mentions of Pilgrim and five competitors. The results are stored as brand-level counts for each measurement run.

This is an experimental model-response visibility proxy, not a measurement of overall AI search visibility or market share.

## Automation

GitHub Actions runs the pipeline weekly.

The workflow:
1. Checks out the repository.
2. Installs Python dependencies.
3. Runs the pipeline using GitHub Secrets.
4. Updates report files.
5. Commits and pushes changed reports.

The workflow can also be triggered manually.

## Important Limitations

- Reddit collection is optional and requires Reddit API credentials.
- Search results are not equivalent to verified individual user conversations.
- Question grouping uses semantic text clustering and should still be reviewed for distinctness.
- Publication dates are unavailable for many collected records, so recency analysis is limited.
- The current share-of-voice method counts brand-name mentions in five Gemini-generated answers.
- AI-cited source URLs are recorded when Gemini includes them in the answer text.
- Content outputs are drafts and require human review before publication.

## Project Status

Core collection, processing, storage, reporting, dashboard, and scheduled automation have been implemented. Documentation and final demonstration are being prepared.

## Repository

[GitHub Repository](https://github.com/naimisht9890-wq/pilgrim-geo-visibility-engine)
