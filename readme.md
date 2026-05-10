#  Automated KPI Extraction & Analytics Dashboard
> End-to-end data pipeline: Unstructured Reports → Structured Metrics → Interactive BI

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Live Demo](https://img.shields.io/badge/Live_Demo-Streamlit-ff69b4)](https://nirrmitt-automated-kpi-pipeline.streamlit.app)

##  Business Impact
Manual KPI tracking from PDFs, emails, and operational reports is error-prone and time-intensive. This pipeline automates the entire workflow:
-  Ingests raw business documents (`data/raw/`)
-  Extracts structured metrics using deterministic parsing + strict schema validation
-  Persists data idempotently to SQLite
-  Exports clean CSV for BI consumption & live dashboard rendering
-  **Result**: Eliminates manual data entry, enables self-service analytics, and provides audit-ready metric lineage.

##  Architecture
```[Raw PDFs/TXT] → Ingestion Layer → Extraction Engine (Regex + Pydantic) → SQLAlchemy Storage → CSV Export → Streamlit + Plotly Dashboard
↑ ↑ ↑ ↑
File Scanner Type/Range Validation Idempotent Upserts Cached Cross-Filtered UI
```


## 🛠️ Tech Stack
| Category | Tools |
|----------|-------|
| **Core** | Python 3.10+, Pydantic v2, SQLAlchemy v2 |
| **Data Processing** | Pandas, Regex, File I/O, Schema Validation |
| **Visualization** | Streamlit, Plotly, Custom CSS, `@st.cache_data` |
| **Storage** | SQLite (ORM), CSV Export |
| **Dev/Reproducibility** | `venv`, `requirements.txt`, Streamlit Cloud |

##  Quick Start
```bash
git clone https://github.com/Nirrmitt/automated-kpi-pipeline.git
cd automated-kpi-pipeline

# Environment setup
python -m venv venv
# Windows: venv\Scripts\Activate.ps1  |  Mac/Linux: source venv/bin/activate
pip install -r requirements.txt

# Run data pipeline
python scripts/run_pipeline.py

# Launch dashboard
streamlit run app.py 
```

✅ Output: Structured KPIs saved to data/kpi_metrics.db + dashboard CSV at data/processed/kpi_dashboard.csv

## Project Structure
```
automated-kpi-pipeline/
├── src/                  # Production-grade modules
│   ├── config.py         # Environment & path management
│   ├── ingestion.py      # Document parsing (PDF/TXT)
│   ├── extraction.py     # Rule-based extraction + Pydantic validation
│   └── storage.py        # SQLAlchemy ORM, upserts, CSV export
├── scripts/
│   └── run_pipeline.py   # CLI orchestrator with Rich terminal UI
├── app.py                # Streamlit dashboard (Plotly, filters, MoM analytics)
├── data/
│   ├── raw/              # Input documents (PDF/TXT)
│   └── processed/        # Exported CSVs for analytics
├── tests/                # Unit tests for extraction logic
└── docs/DECISIONS.md     # Architecture trade-offs & upgrade paths
```

## How It Works

1. Ingestion: Scans data/raw/ for supported formats. Extracts text while preserving metadata (filename, timestamp).
2. Extraction: Applies deterministic regex patterns mapped to a strict KPIRecord Pydantic schema. 3. 3 Validates ranges (e.g., NPS 0–100, Churn 0–100%), date formats, and numeric types at extraction time.
3. Storage: Uses composite keys (source_file + report_date) for idempotent upserts. Prevents duplicate rows on pipeline retries or scheduled runs.
4. Visualization: Streamlit dashboard loads cached CSV, applies cross-filters (date range, source document), calculates MoM deltas, and renders interactive Plotly charts with professional CSS styling.

## Key Engineering Features

✅ 100% Offline & Zero-Cost: No external API dependencies. Fully reproducible locally or on free-tier cloud hosting.
✅ Type-Safe Data Contracts: Pydantic v2 schemas enforce data quality before persistence.
✅ Idempotent Design: Safe to re-run, schedule, or retry without data duplication.
✅ Defensive UI Architecture: @st.cache_data prevents redundant parsing, empty-state handling avoids crashes, and filters apply before rendering.
✅ Modular & Extensible: Swap extraction logic to LangChain/LLM by modifying src/extraction.py (upgrade path documented in docs/DECISIONS.md).

## Architecture Decisions

1. Rule-Based vs. LLM: Chosen deterministic parsing for reliability, speed, and zero cost. LLM upgrade path documented.
2. SQLite over PostgreSQL: Zero-config, single-file, ideal for local pipelines. Swappable via DATABASE_URL in .env.
3. CSV over Direct DB Connector: Avoids Power BI/Streamlit gateway requirements. Enables version-controlled, reproducible analytics.
4. Frontend Strategy: Plotly + custom CSS over default Streamlit components for professional BI-grade interactivity (zoom, hover, cross-filtering).


## Future Enhancements

1. Schedule via Prefect/Airflow with retry logic & alerting
2. Add data quality gates (Great Expectations / Pandera)
3. Containerize with Docker + GitHub Actions CI/CD
4. Wrap pipeline as FastAPI microservice (/health, /kpi, /export)
5. Add Evidently AI monitoring for extraction drift detection

## 🤝 Connect & Contribute
I’m always open to feedback, collaboration, or chat about analytics engineering, automation, or data storytelling.

📧 Email: nirrmit.rtickoo@gmail.com

🌐 Portfolio: [NRT](https://nirrmitt.github.io/NRT-Terminal)

💼 LinkedIn: [Nirrmit R. Tickoo](https://www.linkedin.com/in/n-r-t/)

🐙 GitHub: [ @nirrmitt](https://github.com/Nirrmitt)

🔧 Found a bug or have an idea? Open an issue or submit a PR. I review all contributions!

### 📜 License
MIT ©[Nirrmitt](https://nirrmitt.github.io/NRT-Terminal) Feel free to use, adapt, and build upon this for your own projects or learning journey.
