# CleanScraper | Enterprise Data Extraction Engine

![Python](https://img.shields.io/badge/Python-3.10%2B-4318FF?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF007A?style=for-the-badge&logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-00E396?style=for-the-badge&logo=sqlite&logoColor=white)

> **A high-velocity technical auditing tool combining asynchronous crawling, security header assessment, and topological graph theory to deliver enterprise-grade site analysis.**

---

## Overview

**CleanScraper** is a streamlined data extraction and content analysis platform. Built for performance and clarity, it evaluates standard technical SEO metrics, maps deep network topology, and runs automated security header diagnostics to identify vulnerabilities. 

It features a **Force-Directed Knowledge Graph** to visualize site architecture and an **Extraction Archive** to track historical scan data locally without relying on external cloud databases.

---

## Core Capabilities

### 1. Lightning Fast DOM Parsing
* Utilizes robust networking to rapidly fetch and analyze DOM elements.
* Extracts critical metadata, response times, HTTP statuses, and media asset data.

### 2. Security & Accessibility Audit
* **Security Diagnostics:** Automatically checks for critical HTTP security headers (e.g., `Strict-Transport-Security`, `X-Frame-Options`, `Content-Security-Policy`).
* **Accessibility:** Scans all media assets to identify missing `alt-text` attributes that violate web accessibility standards.

### 3. Topological Site Architecture
* Visualizes internal linking structures using **NetworkX** and **PyVis**.
* Renders a 3D interactive, force-directed graph to map internal routing and identify orphaned nodes.

### 4. Persistent Extraction Archive
* Built-in **SQLite engine** stores audit logs permanently.
* Allows users to load previous extraction records to compare scores over time.

### 5. Automated Compliance Reporting
* Generates polished **PDF Audit Reports** using `FPDF`.
* Summarizes technical telemetry, visual processing metrics, and security vulnerabilities into an exportable document.

---

## Technical Architecture

The system follows a headless, modular architecture:

1. **The Crawler Engine (`src/crawler.py`):** A Python worker that parses DOM structures using `BeautifulSoup4` and handles networking via `Requests`.
2. **The Persistence Layer (`src/database.py`):** A lightweight ORM wrapper around SQLite3 for ACID-compliant data storage.
3. **The Report Generator (`src/report_gen.py`):** A dynamic PDF compiler for off-line reporting.
4. **The Visualization Layer (`src/app.py`):** A reactive, highly-stylized frontend built on Streamlit, utilizing Plotly for metrics and JavaScript bridging for the Knowledge Graph.

---

## Installation & Local Deployment

Follow these steps to deploy the enterprise version locally:

```bash
# 1. Clone the repository
git clone [https://github.com/harshparikh2004/CleanScraper.git](https://github.com/harshparikh2004/CleanScraper.git)
cd CleanScraper

# 2. Create and activate a virtual environment
# For Windows:
python -m venv venv
venv\Scripts\activate
# For macOS/Linux:
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the Platform
streamlit run src/app.py
