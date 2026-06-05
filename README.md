# AI Release Impact Analyzer

## Project Overview
AI Release Impact Analyzer is a Streamlit web application designed to help engineering and QA teams assess release notes, Jira stories, pull request summaries, and code change descriptions. It predicts impacted modules, regression risk, required test coverage, edge cases, and release readiness for financial mobile application releases.

## Problem Statement
Engineering teams often need a fast, consistent way to understand release impact for complex financial applications. This tool helps translate release descriptions into a structured risk assessment, test plan, edge-case coverage, and readiness checklist.

## Features
- Paste release notes, Jira story details, or PR summaries.
- Detect impacted modules such as Portfolio, Balances, Positions, Account Selector, Trade Restrictions, Margin, Options, Watchlist, Login, Accessibility, and API / Networking.
- Compute a risk score from 1 to 5 with labels from Low to Critical.
- Generate regression test recommendations grouped by module.
- Identify edge cases like margin vs cash accounts, API failures, sorting persistence, and accessibility focus.
- Provide a release readiness checklist for QA and release teams.
- Retrieve similar historical patterns from a local knowledge base.
- Export the analysis as a Markdown report.

## AI / ML Concepts Used
- Rule-based NLP-style keyword detection for impacted modules.
- Simple text similarity scoring for retrieving relevant historical patterns.
- Optional OpenAI integration for summary generation if `OPENAI_API_KEY` is available.

## Tech Stack
- Python
- Streamlit
- Rule-based NLP logic

## How to Run Locally
1. Install Python 3.10+.
2. Create a virtual environment and activate it.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. If you want OpenAI summary support, create a `.env` file from the example:

```bash
cp .env.example .env
# then edit .env and add your OpenAI key
```

5. Make sure `.env` is not committed to source control. The project includes a `.gitignore` file that excludes `.env` so your API key stays private.

6. Start the app:

```bash
streamlit run app.py
```

## Sample Input
```text
Added Trade Restrictions service for margin accounts. Updated balances API from GraphQL to REST. Modified account selector behavior in Portfolio tab. Added sorting persistence for positions list.
```

## Sample Output
The app generates:
- Impacted modules like Portfolio, Balances, Trade Restrictions, Margin, Account Selector, Positions, API / Networking, and Regression Testing.
- A risk score with explanation.
- Regression test recommendations by module.
- Edge cases and a release readiness checklist.
- Similar historical patterns to improve analysis.
- A downloadable Markdown report.

## Resume Bullet
Built an AI-powered Release Impact Analyzer using Streamlit, NLP-style impact detection, risk scoring, and RAG-inspired historical pattern retrieval to predict affected modules, recommend regression tests, identify edge cases, and generate release-readiness summaries for financial mobile application releases.

## Future Enhancements
- Add vector embeddings for more advanced historical similarity.
- Integrate additional release data sources such as Jira metadata and Git diff analysis.
- Add authentication and persistent project dashboards.
- Support exporting to PDF or Jira-friendly format.
