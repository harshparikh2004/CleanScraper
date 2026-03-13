# CleanScraper | Automated Web Assessment Platform

![Python](https://img.shields.io/badge/Python-3.10%2B-00FFAA?style=for-the-badge&logo=python&logoColor=black)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-00B4D8?style=for-the-badge&logo=streamlit&logoColor=white)
![Gemini AI](https://img.shields.io/badge/AI_Engine-Google_Gemini-0b0f19?style=for-the-badge&logo=google&logoColor=white)

> **A prototype for automated web performance and accessibility analysis, utilizing asynchronous networking and AI-driven image recognition.**

## Project Overview
CleanScraper is an exploratory diagnostic tool built to assess modern web architectures. It evaluates standard technical metrics while leveraging an AI Vision model to automatically audit digital accessibility components, specifically targeting missing image alternative text.

## Core Capabilities
* **Diagnostic Crawling:** Asynchronously evaluates DOM structures for standard health metrics.
* **Topological Mapping:** Generates a force-directed network graph to visualize internal domain routing and architecture.
* **Accessibility Vision AI:** Utilizes Google Gemini to detect missing attributes and suggest context-aware replacements for visual assets.
* **Immutable Audit Ledger:** Stores historical scan data in a local SQLite database for chronological performance tracking.

## Local Deployment
```bash
# Install dependencies
pip install -r requirements.txt

# Configure Environment Variables
echo "GOOGLE_API_KEY=your_api_key_here" > .env

# Launch the Application
streamlit run src/app.py