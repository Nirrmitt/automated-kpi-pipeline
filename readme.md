<h1 align="center">Automated KPI Extraction &amp; Analytics Dashboard</h1>

<p align="center">
  <strong>An end-to-end, offline data pipeline that turns unstructured business reports into validated KPI records and an interactive analytics dashboard.</strong><br>
  Ingest PDF/TXT reports, extract metrics with deterministic rules, persist them idempotently, and explore them in Streamlit.
</p>

<p align="center">
  <a href="https://github.com/Nirrmitt/Automated-KPI-Extraction--Analytics-Dashboard"><img src="https://img.shields.io/badge/Source-GitHub-24292F?style=flat&logo=github&logoColor=white" alt="Source on GitHub"></a>
  <a href="https://nirrmitt.github.io/NRT-Terminal/demos/kpi.html"><img src="https://img.shields.io/badge/Live_Demo-In_browser-38bdf8?style=flat" alt="Live demo"></a>
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/License-MIT-2ea44f?style=flat" alt="MIT license">
</p>

**Automated KPI Extraction & Analytics Dashboard** replaces manual KPI copy-and-paste from reports with a small, auditable pipeline. It reads text from PDF and TXT reports, pulls out report date, revenue, churn rate, and NPS with regular expressions, validates the result against a Pydantic schema, upserts it into SQLite, exports a CSV, and serves a Streamlit + Plotly dashboard with metric cards, trend charts, filters, and CSV export.

**Project:** [Source code](https://github.com/Nirrmitt/Automated-KPI-Extraction--Analytics-Dashboard) · [Live in-browser demo](https://nirrmitt.github.io/NRT-Terminal/demos/kpi.html)

> **Demo scope:** the live demo is a lightweight in-browser version running on sample data, built into the [portfolio](https://github.com/Nirrmitt/NRT-Terminal) (`demos/kpi.html`). It is not the Streamlit app itself. The extractor is a small rule-based prototype tuned to simple report layouts, not a general document-understanding system. See [Known limitations and next steps](#known-limitations-and-next-steps).

## Contents

- [What it demonstrates](#what-it-demonstrates)
- [At a glance](#at-a-glance)
- [Architecture](#architecture)
- [Extraction rules](#extraction-rules)
- [Dashboard](#dashboard)
- [Run locally](#run-locally)
- [Usage and sample output](#usage-and-sample-output)
- [Configuration](#configuration)
- [Design decisions](#design-decisions)
- [Known limitations and next steps](#known-limitations-and-next-steps)
- [Development and testing](#development-and-testing)
- [Project layout](#project-layout)

## What it demonstrates

- **Unstructured-to-structured ingestion:** `src/ingestion.py` scans `data/raw/` for `.pdf` (via pdfplumber) and `.txt` files and returns filename, text, and an ingestion timestamp for each.
- **Deterministic extraction:** regex rules in `src/extraction.py` find the first `YYYY-MM-DD` date, revenue, churn percentage, and NPS in normalized text. No LLM or network call is involved.
- **Schema validation:** a Pydantic `KPIRecord` checks date format (`YYYY-MM-DD`), churn in 0–100, and NPS in 0–100.
- **Idempotent persistence:** SQLAlchemy stores records in SQLite keyed by `source_file` + `report_date`, so re-running the pipeline updates rows instead of duplicating them.
- **BI-ready export:** the latest records are written to `data/processed/kpi_dashboard.csv`.
- **Interactive dashboard:** Streamlit and Plotly provide KPI cards with period-over-period deltas, trend tabs, a retention donut, a searchable and sortable table, summary statistics, and CSV download.
- **Resilient data loading:** the dashboard reads SQLite first, then the CSV, then a built-in 12-month demo dataset, and cleans column names, dates, and numeric types defensively.
- **Readable CLI:** `scripts/run_pipeline.py` reports progress and a results table with Rich.

## At a glance

| | |
|---|---|
| **Language / core** | Python 3.10+, Pydantic v2, SQLAlchemy 2 |
| **Ingestion** | pdfplumber (PDF), plain-text reader |
| **Extraction** | Regular expressions + Pydantic validation (no LLM) |
| **Storage** | SQLite (`data/kpi_metrics.db`), CSV export; `DATABASE_URL` is configurable |
| **Dashboard** | Streamlit, Plotly, Pandas, custom CSS, `@st.cache_data` |
| **CLI** | Rich |

## Architecture

```mermaid
flowchart LR
  R[PDF / TXT reports in data/raw] --> I[Ingestion: pdfplumber / text read]
  I --> E[Extraction: regex rules]
  E --> V[Pydantic KPIRecord validation]
  V --> S[(SQLite upsert: source_file + report_date)]
  S --> C[CSV export: data/processed]
  S --> D[Streamlit + Plotly dashboard]
  C --> D
```

1. **Ingest:** every `.pdf` and `.txt` file in `data/raw/` is read; the folder is created if missing.
2. **Extract and validate:** `extract_kpis` normalizes whitespace, applies the regex rules, and builds a `KPIRecord`.
3. **Store:** `save_kpi` inserts a row or updates the existing one with the same `source_file_report_date` id.
4. **Export:** `export_to_csv` writes the latest records (10 by default, newest ingestion first) to CSV.
5. **Visualize:** the dashboard loads data (cached for 60 seconds), applies the date-range filter, and renders the views below.

## Extraction rules

| Field | Rule | If not found |
|---|---|---|
| `report_date` | First `YYYY-MM-DD` in the text | Today's date |
| `revenue_usd` | Tries, in order: a number followed by `USD`; `Revenue:` followed by a number; `<n>M USD` (scaled by 1,000,000). Commas and an optional `$` are handled | `0.0` |
| `churn_rate_pct` | `Churn` or `Churn Rate` followed by a number and `%` | `0.0` |
| `nps_score` | `NPS` followed by `:` or whitespace and an integer | `0` |

Values then pass through `KPIRecord`, which rejects malformed dates and churn or NPS outside 0–100. A record that fails validation is reported as a failure for that file in the pipeline output and is not stored.

## Dashboard

- **Sidebar:** date-range slider, a **Run Local Pipeline** button (runs `scripts/run_pipeline.py`, clears the cache, and reloads), and a label showing the active data source.
- **Key metrics:** latest revenue, average churn, average NPS, and (when an `active_users` column exists) active users, with previous-period deltas.
- **Trend analysis:** tabs for revenue, NPS, churn, and a combined view.
- **Retention split and bar chart:** average retained vs. churned share, plus a comparison bar chart.
- **Records table:** text search and sorting, with progress-style churn and formatted currency columns.
- **Period summary:** totals, averages, best/worst periods, and growth for the selected range.
- **Export:** download the currently filtered data as CSV.
- **Empty states:** a clear message appears when the selected range has no data.

## Run locally

```bash
git clone https://github.com/Nirrmitt/Automated-KPI-Extraction--Analytics-Dashboard.git
cd Automated-KPI-Extraction--Analytics-Dashboard

python -m venv venv
# Windows: venv\Scripts\Activate.ps1  |  Mac/Linux: source venv/bin/activate
pip install -r requirements.txt

# 1. Put .pdf / .txt reports in data/raw/ (see the sample below)
# 2. Run the pipeline
python scripts/run_pipeline.py

# 3. Launch the dashboard
streamlit run app.py
```

If `data/raw/` is empty the pipeline prints a warning and the dashboard falls back to the CSV or built-in demo data.

## Usage and sample output

Create `data/raw/sample_kpi_report.txt`:

```text
Q3 2024 Sales Operations Report
Report Date: 2024-09-30

Total Revenue: $1,245,000 USD
Customer Churn Rate: 4.2%
Net Promoter Score (NPS): 72

Notes: Strong enterprise growth, slight uptick in SMB churn.
```

Run `python scripts/run_pipeline.py`. The pipeline logs each insert or update and prints a table of the latest records. The CSV committed in `data/processed/kpi_dashboard.csv` shows the result for this report:

```csv
source_file,report_date,revenue_usd,churn_rate_pct,nps_score,ingested_at
sample_kpi_report.txt,2024-09-30,1245000.0,4.2,0,2026-05-08T12:02:15.674300
```

Date, revenue, and churn are extracted correctly. NPS is recorded as `0` because the rule expects `NPS` directly followed by `:` or whitespace and a number, while this report writes `(NPS): 72`. This is a real limitation of the current rules; see below.

## Configuration

Settings are read from the environment (or a `.env` file) in `src/config.py`.

| Variable | Default | Used for |
|---|---|---|
| `DATABASE_URL` | `sqlite:///data/kpi_metrics.db` | SQLAlchemy database used by storage |
| `OPENAI_API_KEY`, `LLM_MODEL` | empty / `gpt-4o-mini` | Defined for a future LLM extractor; **not used by the current code** |

## Design decisions

- **Rules over an LLM:** deterministic parsing is fast, free, reproducible, and works offline. The extractor is isolated in `extract_kpis`, so it can be replaced behind the same `KPIRecord` contract.
- **SQLite by default:** zero-configuration and single-file; `DATABASE_URL` allows another SQLAlchemy backend.
- **CSV export:** gives BI tools and the dashboard a simple, diff-friendly hand-off without a database connector.
- **Plotly and custom CSS:** hover, zoom, and styled charts beyond default Streamlit components.

## Known limitations and next steps

Current limitations:

- **Narrow regex rules:** extraction depends on specific label wording. As shown above, `Net Promoter Score (NPS): 72` is missed. Tables, multi-period reports, and scanned PDFs without selectable text are not handled.
- **Silent defaults:** missing revenue, churn, or NPS become `0` (and a missing date becomes today), which can be indistinguishable from real zeros. The validation fallback in `extract_kpis` simply rebuilds the same record, so it does not add real protection beyond the first validation.
- **One record per file:** each report yields a single KPI row.
- **Export scope:** the CSV and dashboard database query return only the 10 most recently ingested records.
- **Dashboard navigation:** the sidebar page selector (Overview, Revenue, Churn, NPS) currently changes the header label only; all sections appear on one page.
- **No automated tests or CI:** there is no `tests/` directory or workflow yet.
- **Unused dependencies and config:** `requirements.txt` lists LangChain and several other packages, and `OPENAI_API_KEY`/`LLM_MODEL` are defined, but the current code does not use an LLM.
- **Illustrative data:** the committed database and CSV hold sample data only.

Next steps:

1. Broaden extraction patterns (for example `(NPS):`) and make missing values explicit (`None`) rather than `0`.
2. Add unit tests for the extractor, upsert idempotency, and dashboard data cleaning, then a GitHub Actions workflow.
3. Add data-quality checks and report which fields were not found per file.
4. Optionally add an LLM- or table-based extractor behind the same schema, and schedule the pipeline.
5. Prune unused dependencies and add a `LICENSE` file.

## Development and testing

There is no automated test suite yet. A quick manual check:

```bash
python scripts/run_pipeline.py      # runs end to end; inspect the printed table and data/processed/kpi_dashboard.csv
streamlit run app.py                # inspect the dashboard against the SQLite/CSV data
```

Re-running the pipeline on the same files should print `Updated` rather than `Inserted`, which confirms the idempotent upsert.

## Project layout

```text
.
├── app.py                    # Streamlit dashboard (Plotly charts, filters, table, export)
├── scripts/
│   └── run_pipeline.py       # CLI: ingest -> extract -> store -> report -> CSV export
├── src/
│   ├── config.py             # Environment settings and raw-data path
│   ├── ingestion.py          # PDF/TXT reading
│   ├── extraction.py         # Regex extraction + Pydantic KPIRecord
│   └── storage.py            # SQLAlchemy model, upsert, query, CSV export
├── data/
│   ├── raw/                  # Input reports (.pdf / .txt)
│   ├── processed/            # Exported dashboard CSV
│   └── kpi_metrics.db        # SQLite database
├── .env.example
└── requirements.txt
```

## 🤝 Connect & Contribute
I’m always open to feedback, collaboration, or chat about analytics engineering, automation, or data storytelling.

📧 Email: nirrmit.rtickoo@gmail.com

🌐 Portfolio: [NRT](https://nirrmitt.github.io/NRT-Terminal)

💼 LinkedIn: [Nirrmit R. Tickoo](https://www.linkedin.com/in/n-r-t/)

🐙 GitHub: [ @nirrmitt](https://github.com/Nirrmitt)

🔧 Found a bug or have an idea? Open an issue or submit a PR. I review all contributions!

### 📜 License
MIT ©[Nirrmitt](https://nirrmitt.github.io/NRT-Terminal) Feel free to use, adapt, and build upon this for your own projects or learning journey.
