"""
Singapore Salary Insights Platform — Streamlit Dashboard
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

DATA_DIR = Path("data")

st.set_page_config(
    page_title="SG Salary Insights",
    page_icon="💼",
    layout="wide",
)


@st.cache_data
def load(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / name)


# ── Sidebar ──────────────────────────────────────────────────────────

st.sidebar.title("SG Salary Insights")
page = st.sidebar.radio(
    "Navigate",
    [
        "Overview",
        "By Category",
        "By Position Level",
        "By Experience",
        "Salary Trends",
        "Top Companies",
        "Explore Data",
    ],
)

# ── Pages ────────────────────────────────────────────────────────────

if page == "Overview":
    st.title("Singapore Salary Insights Platform")
    st.markdown(
        "Interactive dashboard built from **1M+ job postings** on MyCareersFuture."
    )

    col1, col2, col3 = st.columns(3)

    by_cat = load("salary_by_category.csv")
    trend = load("salary_trend.csv")

    col1.metric("Job Categories", len(by_cat))
    col2.metric("Total Listings Analysed", f"{by_cat['job_count'].sum():,}")
    col3.metric(
        "Overall Median Salary",
        f"${trend['median_salary'].median():,.0f}",
    )

    st.subheader("Median Salary by Category")
    fig = px.bar(
        by_cat.head(20),
        x="median_salary",
        y="primary_category",
        orientation="h",
        labels={"median_salary": "Median Monthly Salary (SGD)", "primary_category": "Category"},
    )
    fig.update_layout(yaxis=dict(autorange="reversed"), height=600)
    st.plotly_chart(fig, use_container_width=True)


elif page == "By Category":
    st.title("Salary by Job Category")
    df = load("salary_by_category.csv")

    st.dataframe(
        df.style.format(
            {"median_salary": "${:,.0f}", "mean_salary": "${:,.0f}", "min_salary": "${:,.0f}", "max_salary": "${:,.0f}", "job_count": "{:,}"}
        ),
        use_container_width=True,
    )

    fig = px.bar(
        df,
        x="primary_category",
        y=["median_salary", "mean_salary"],
        barmode="group",
        labels={"value": "Salary (SGD)", "primary_category": "Category"},
    )
    fig.update_layout(xaxis_tickangle=-45, height=500)
    st.plotly_chart(fig, use_container_width=True)


elif page == "By Position Level":
    st.title("Salary by Position Level")
    df = load("salary_by_position.csv")

    fig = px.bar(
        df,
        x="positionLevels",
        y="median_salary",
        color="job_count",
        labels={"median_salary": "Median Salary (SGD)", "positionLevels": "Position Level", "job_count": "Listings"},
    )
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df, use_container_width=True)


elif page == "By Experience":
    st.title("Salary by Minimum Years of Experience")
    df = load("salary_by_experience.csv")

    fig = px.line(
        df,
        x="minimumYearsExperience",
        y="median_salary",
        markers=True,
        labels={"median_salary": "Median Salary (SGD)", "minimumYearsExperience": "Min. Years Experience"},
    )
    fig.update_layout(height=450)
    st.plotly_chart(fig, use_container_width=True)

    fig2 = px.bar(
        df,
        x="minimumYearsExperience",
        y="job_count",
        labels={"job_count": "Number of Listings", "minimumYearsExperience": "Min. Years Experience"},
    )
    st.plotly_chart(fig2, use_container_width=True)


elif page == "Salary Trends":
    st.title("Salary Trends Over Time")
    trend = load("salary_trend.csv")

    fig = px.line(
        trend,
        x="year_month",
        y=["median_salary", "mean_salary"],
        labels={"year_month": "Month", "value": "Salary (SGD)"},
    )
    fig.update_layout(height=450, xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Listings Volume")
    fig2 = px.bar(
        trend,
        x="year_month",
        y="job_count",
        labels={"year_month": "Month", "job_count": "Listings"},
    )
    fig2.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig2, use_container_width=True)

    # Category breakdown
    st.subheader("Trends by Category")
    cat_trend = load("category_trend.csv")
    categories = sorted(cat_trend["primary_category"].dropna().unique())
    selected = st.multiselect("Select categories", categories, default=categories[:5])
    if selected:
        filtered = cat_trend[cat_trend["primary_category"].isin(selected)]
        fig3 = px.line(
            filtered,
            x="year_month",
            y="median_salary",
            color="primary_category",
            labels={"year_month": "Month", "median_salary": "Median Salary (SGD)", "primary_category": "Category"},
        )
        fig3.update_layout(height=500, xaxis_tickangle=-45)
        st.plotly_chart(fig3, use_container_width=True)


elif page == "Top Companies":
    st.title("Top-Paying Companies (10+ listings)")
    df = load("top_companies.csv")

    fig = px.bar(
        df.head(30),
        x="median_salary",
        y="postedCompany_name",
        orientation="h",
        color="job_count",
        labels={"median_salary": "Median Salary (SGD)", "postedCompany_name": "Company", "job_count": "Listings"},
    )
    fig.update_layout(yaxis=dict(autorange="reversed"), height=700)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df, use_container_width=True)


elif page == "Explore Data":
    st.title("Explore Cleaned Data")
    df = load("cleaned_sample.csv")

    st.write(f"Showing a **200K-row sample** of the cleaned dataset.")

    # Filters
    col1, col2 = st.columns(2)
    categories = sorted(df["primary_category"].dropna().unique())
    selected_cat = col1.multiselect("Category", categories)
    positions = sorted(df["positionLevels"].dropna().unique())
    selected_pos = col2.multiselect("Position Level", positions)

    salary_range = st.slider(
        "Salary range (SGD)",
        int(df["average_salary"].min()),
        int(df["average_salary"].max()),
        (2000, 15000),
    )

    filtered = df[
        (df["average_salary"] >= salary_range[0])
        & (df["average_salary"] <= salary_range[1])
    ]
    if selected_cat:
        filtered = filtered[filtered["primary_category"].isin(selected_cat)]
    if selected_pos:
        filtered = filtered[filtered["positionLevels"].isin(selected_pos)]

    st.write(f"**{len(filtered):,}** listings match your filters.")
    st.dataframe(filtered, use_container_width=True, height=500)
