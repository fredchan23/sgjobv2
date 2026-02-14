# Singapore Salary Insights Platform

Interactive dashboard analysing **1M+ job postings** from MyCareersFuture to reveal salary trends across categories, position levels, experience, and companies.

## Quick Start

```bash
pip install -r requirements.txt

# 1. Process the raw CSV (run once locally)
python data_processing.py

# 2. Launch the dashboard
streamlit run app.py
```

## Project Structure

```
├── SGJobData.csv           # Raw data (273 MB, git-ignored)
├── data_processing.py      # Cleans raw CSV → aggregated files in data/
├── data/                   # Processed CSVs (committed to repo)
│   ├── salary_by_category.csv
│   ├── salary_by_position.csv
│   ├── salary_by_experience.csv
│   ├── salary_trend.csv
│   ├── category_trend.csv
│   ├── top_companies.csv
│   └── cleaned_sample.csv
├── app.py                  # Streamlit dashboard
├── requirements.txt
└── README.md
```

## Deployment

The processed CSVs in `data/` are small enough to commit to GitHub. To deploy on **Streamlit Community Cloud**, connect the repo and set `app.py` as the main file.
