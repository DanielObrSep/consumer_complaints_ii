# CONSUMER_COMPLAINTS_II

This project is a fully reproducible data pipeline and BI dashboard for analizing consumer complaints. It covers data ingestion, transformation, testing, analysis, and visualization using dbt, DuckDB, Python, and Power BI.

# Tech Stack

- dbt (with DuckDB as the engine)  
- Python (pandas, pathlib, os, duckdb, argparse, re, unicodedata)  
- Power BI (for final dashboard)  

# Project Structure

```
CONSUMER_COMPLAINTS_II/
├── data_raw/                           # Original CSV file from Maven Analytics
├── dbt_consumer_complaints_ii/         # dbt project (staging, marts, tests,seeds)
├── notebooks/                          # Cleaning and analysis
│   ├── see_data.ipynb
│   ├── see_data_cleaning.ipynb
├── reports/                            # Power BI .pbix and dashboard.pdf
├── scr/                                # Cleaning python and test
│   ├── clean.py      
│   ├── test_clean.py                 
├── requirements.txt                    # Python requirements
├── .gitignore                          # Excludes .duckdb, target/, checkpoints, etc.
├── README.md                           # This file
├── MAKEFILE                            # Automation commands (env, clean, dbt, docs)
└── dev.duckdb                          # DuckDB database file
```

# CREATE ENV
make env                    # Generates VENV

# CLEANING & GENERATE SEED
make clean_data             # RUN CLEANING DATABASE ACCOUNT
make test                   # RUN CLEANING TEST

# dbt
make dbt_run     # dbt deps + dbt seed + dbt run
make dbt_test    # dbt test
make dbt_docs    # dbt docs generate + dbt docs serve

# Pipeline completo
make pipeline    # clean + env + clean_data + test + dbt_run + dbt_test



