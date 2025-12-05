# SaaS Analytics Data Pipeline (Python)

This project is an end-to-end **data engineering pipeline** for a mock SaaS (software-as-a-service) platform.  
It simulates extracting data from an API, transforming it into analytics-ready tables, and loading it as **CSV and Parquet** for downstream use.

Built by: **Erik Brooks**

---

## 🔧 Tech Stack

- **Python 3**
- **Pandas** for data manipulation
- **PyArrow** (via pandas) for Parquet export
- **Pathlib / dataclasses** for clean, modern Python code

---

## 📂 Project Structure

```text
saas-data-pipeline/
│
├── data/
│   ├── customers.csv
│   ├── plans.csv
│   ├── subscriptions.csv
│   └── usage_events.csv
│
├── pipeline/
│   ├── extract.py          # Mock API client + extraction functions
│   ├── transform.py        # Cleaning, enrichment, and aggregations
│   ├── load.py             # Save outputs as CSV and Parquet
│   └── run_pipeline.py     # Orchestrates the full ETL pipeline
│
├── outputs/
│   ├── csv/                # Pipeline outputs in CSV format
│   └── parquet/            # Pipeline outputs in Parquet format
│
└── README.md
