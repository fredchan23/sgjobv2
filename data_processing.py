"""
Data processing script for Singapore Job Data.
Cleans the raw 273MB CSV and produces smaller aggregated files
suitable for Streamlit Community Cloud deployment.
"""

import ast
import pandas as pd
from pathlib import Path

RAW_CSV = Path("SGJobData.csv")
DATA_DIR = Path("data")


def load_raw_data() -> pd.DataFrame:
    print(f"Loading {RAW_CSV} ...")
    df = pd.read_csv(RAW_CSV)
    print(f"  Loaded {len(df):,} rows, {len(df.columns)} columns")
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    print("Cleaning data ...")

    # Parse posting date
    df["posting_date"] = pd.to_datetime(
        df["metadata_newPostingDate"], errors="coerce"
    )
    df["year_month"] = df["posting_date"].dt.to_period("M").astype(str)
    df["year"] = df["posting_date"].dt.year

    # Keep only monthly salaries to make comparisons meaningful
    df = df[df["salary_type"] == "Monthly"].copy()

    # Drop rows without salary info
    df = df.dropna(subset=["salary_minimum", "salary_maximum"])

    # Recompute average salary for consistency
    df["average_salary"] = (df["salary_minimum"] + df["salary_maximum"]) / 2

    # Extract primary category from JSON-like string
    def extract_primary_category(val):
        try:
            items = ast.literal_eval(val)
            if items:
                return items[0]["category"]
        except Exception:
            return None
        return None

    df["primary_category"] = df["categories"].apply(extract_primary_category)

    # Normalise text columns
    df["positionLevels"] = df["positionLevels"].str.strip()
    df["employmentTypes"] = df["employmentTypes"].str.strip()

    # Drop unnecessary columns
    keep_cols = [
        "title",
        "postedCompany_name",
        "primary_category",
        "positionLevels",
        "employmentTypes",
        "minimumYearsExperience",
        "numberOfVacancies",
        "salary_minimum",
        "salary_maximum",
        "average_salary",
        "metadata_totalNumberJobApplication",
        "metadata_totalNumberOfView",
        "posting_date",
        "year_month",
        "year",
    ]
    df = df[[c for c in keep_cols if c in df.columns]]

    print(f"  {len(df):,} rows after cleaning")
    return df


# ── Aggregation helpers ──────────────────────────────────────────────

def agg_salary_by_category(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("primary_category")
        .agg(
            median_salary=("average_salary", "median"),
            mean_salary=("average_salary", "mean"),
            min_salary=("salary_minimum", "min"),
            max_salary=("salary_maximum", "max"),
            job_count=("average_salary", "size"),
        )
        .reset_index()
        .sort_values("median_salary", ascending=False)
    )


def agg_salary_by_position(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("positionLevels")
        .agg(
            median_salary=("average_salary", "median"),
            mean_salary=("average_salary", "mean"),
            job_count=("average_salary", "size"),
        )
        .reset_index()
        .sort_values("median_salary", ascending=False)
    )


def agg_salary_trend(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("year_month")
        .agg(
            median_salary=("average_salary", "median"),
            mean_salary=("average_salary", "mean"),
            job_count=("average_salary", "size"),
        )
        .reset_index()
        .sort_values("year_month")
    )


def agg_salary_by_experience(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("minimumYearsExperience")
        .agg(
            median_salary=("average_salary", "median"),
            mean_salary=("average_salary", "mean"),
            job_count=("average_salary", "size"),
        )
        .reset_index()
        .sort_values("minimumYearsExperience")
    )


def agg_top_companies(df: pd.DataFrame, n: int = 50) -> pd.DataFrame:
    return (
        df.groupby("postedCompany_name")
        .agg(
            median_salary=("average_salary", "median"),
            mean_salary=("average_salary", "mean"),
            job_count=("average_salary", "size"),
        )
        .reset_index()
        .query("job_count >= 10")
        .sort_values("median_salary", ascending=False)
        .head(n)
    )


def agg_category_trend(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["year_month", "primary_category"])
        .agg(
            median_salary=("average_salary", "median"),
            job_count=("average_salary", "size"),
        )
        .reset_index()
        .sort_values("year_month")
    )


# ── Main ─────────────────────────────────────────────────────────────

def main():
    DATA_DIR.mkdir(exist_ok=True)

    df = load_raw_data()
    df = clean(df)

    outputs = {
        "salary_by_category.csv": agg_salary_by_category,
        "salary_by_position.csv": agg_salary_by_position,
        "salary_trend.csv": agg_salary_trend,
        "salary_by_experience.csv": agg_salary_by_experience,
        "top_companies.csv": agg_top_companies,
        "category_trend.csv": agg_category_trend,
    }

    for filename, func in outputs.items():
        result = func(df)
        path = DATA_DIR / filename
        result.to_csv(path, index=False)
        print(f"  Wrote {path}  ({len(result):,} rows)")

    # Also save a compact version of the cleaned data (sampled if huge)
    if len(df) > 200_000:
        sample = df.sample(n=200_000, random_state=42)
    else:
        sample = df
    sample.to_csv(DATA_DIR / "cleaned_sample.csv", index=False)
    print(f"  Wrote data/cleaned_sample.csv  ({len(sample):,} rows)")

    print("Done!")


if __name__ == "__main__":
    main()
