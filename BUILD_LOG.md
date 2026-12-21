# BUILD LOG — Pilgrim GEO Visibility Engine

## Project Overview

**Project:** Pilgrim GEO/AEO Visibility Engine  
**Challenge:** Pilgrim AI Intern — Track 05  
**Category:** Hair Fall and Hair Growth  
**Development period:** December 2026

The objective is to build a system that discovers audience questions, identifies recurring themes, recommends content opportunities, and measures brand mentions in AI-generated answers.

---

## Development Progress

### 1. Project Setup
- Created the project repository and directory structure.
- Configured Python environment and dependencies.
- Created `.gitignore` to exclude credentials, virtual environments, and local database files.

### 2. Data Collection
- Integrated Tavily Search API.
- Created search queries around hair fall, hair growth, and product experiences in India.
- Implemented URL-based duplicate identification.
- Collected publicly discoverable Quora pages.
- Added optional official Reddit collection through PRAW.

### 3. Data Normalization and Storage
- Implemented discussion normalization and validation.
- Initially stored records in SQLite.
- Migrated 72 existing records to Supabase.
- Replaced SQLite-based application storage with Supabase REST API.
- Verified that all 72 records were migrated.
- Tested duplicate prevention using source IDs.

### 4. Discussion Auditing
- Implemented rule-based classification of collected records.
- Added candidate, manual-review, and likely-irrelevant classifications.
- Preserved previous review decisions when new records were collected.
- Added CSV output for human review.

### 5. Question Grouping
- Implemented rule-based question categorization.
- Grouped collected records into recurring hair-care themes.
- Counted mentions for each group.
- Exported the top question groups to `output/questions.csv`.

### 6. AI-Based Share of Voice
- Integrated Google Gemini API.
- Defined five fixed hair-care questions.
- Generated answers and checked brand-name mentions.
- Compared Pilgrim against Minimalist, Mamaearth, The Derma Co, Plum, and WOW Skin Science.
- Saved measurement results to `output/share_of_voice.csv`.

### 7. Content Recommendations
Created three Markdown content drafts based on identified themes:

- Hair growth products.
- Hair fall after relocation.
- Understanding hair fall.

The drafts avoid promises of curing hair fall or guaranteeing hair regrowth.

### 8. Dashboard
- Developed an interactive Streamlit dashboard.
- Added overview metrics and visualizations.
- Added audience-question exploration.
- Added brand visibility comparisons and historical measurements.
- Added data and methodology explanations.
- Redesigned the dashboard with a dark-themed interface.

### 9. Automation and Deployment
- Created a GitHub Actions workflow.
- Configured weekly scheduled execution.
- Added manual workflow triggering.
- Configured GitHub Secrets for API credentials and Supabase access.
- Tested the workflow successfully.
- Verified that updated output reports were committed automatically.
- Deployed the dashboard using Streamlit Community Cloud.

### 10. Final Documentation
- Prepared project README.
- Documented architecture, setup instructions, methodology, and limitations.
- Prepared this development log.

---

## Validation and Testing

| Component | Validation |
|---|---|
| Tavily collection | Collection executed successfully |
| Data normalization | Integrated into collection pipeline |
| Supabase migration | 72 records migrated and verified |
| Duplicate prevention | Upsert tested |
| Discussion auditing | CSV review output generated |
| Question grouping | Question groups exported |
| Gemini integration | Model response tested |
| Share of voice | Brand measurement CSV generated |
| Content drafts | Three Markdown files created |
| Streamlit dashboard | Deployed and opened |
| GitHub Actions | Manual workflow execution succeeded |
| Git synchronization | Rebase and push completed successfully |

---

## Known Limitations

1. Reddit collection is optional and requires Reddit API credentials.
2. Search result pages do not necessarily represent individual user conversations.
3. Semantic clustering can merge or separate ambiguous questions and requires human review.
4. Publication dates are missing for many records, limiting recency analysis.
5. Share of voice is based on five fixed Gemini questions and is not representative of all AI answers.
6. Cited URL extraction depends on the model including usable URLs in its response.
7. Human review is required before publishing generated content.

---

## Current Status

Core pipeline, database integration, question analysis, AI mention measurement, content drafts, dashboard, and weekly automation have been implemented.

Final documentation and project demonstration are being prepared.
