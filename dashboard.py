from pathlib import Path
from dotenv import load_dotenv

import os
import pandas as pd
import streamlit as st
import plotly.express as px
from datetime import datetime

load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from tools import data_quality, portfolio_summary

st.set_page_config(
    page_title="Clinical Data Product Platform",
    page_icon="📊",
    layout="wide"
)

st.title("Clinical Data Product Platform")

st.caption(
    "Databricks | Unity Catalog | Delta Lake | Claude MCP"
)

st.info(
    "Independent educational project using synthetic "
    "clinical trial data."
)

# Load live data
@st.cache_data(ttl=60)
def load_data():
    quality = data_quality()
    portfolio = pd.DataFrame(portfolio_summary())
    return quality, portfolio

st.sidebar.title("Data Product Controls")

if st.sidebar.button("Refresh Live Data"):
    st.cache_data.clear()

backend = os.getenv("CLINICAL_BACKEND", "sqlite")

st.sidebar.write("Data source:", backend)
st.sidebar.write("Catalog: workspace")
st.sidebar.write("Schema: clinical_demo")

try:
    with st.spinner("Retrieving clinical data..."):
        quality, df = load_data()

except Exception as e:
    st.error(
        "Unable to retrieve data. Check your "
        "Databricks warehouse and connection settings."
    )
    st.stop()

st.sidebar.success("Data successfully retrieved")

# Data quality metrics
total = quality["total"]
accepted = quality["accepted"]
rejected = quality["rejected"]

acceptance_rate = accepted / total * 100 if total else 0

st.subheader("Data Quality Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Records", f"{total:,}")
c2.metric("Accepted Records", f"{accepted:,}")
c3.metric("Quarantined Records", f"{rejected:,}")
c4.metric("Acceptance Rate", f"{acceptance_rate:.2f}%")

st.progress(accepted / total if total else 0.0)

if accepted + rejected == total:
    st.success("Data reconciliation check passed.")
else:
    st.warning("Data reconciliation mismatch detected.")

# Portfolio filters
st.sidebar.subheader("Portfolio Filters")

countries = st.sidebar.multiselect(
    "Country",
    sorted(df["country"].unique()),
    default=sorted(df["country"].unique())
)

arms = st.sidebar.multiselect(
    "Treatment Arm",
    sorted(df["arm"].unique()),
    default=sorted(df["arm"].unique())
)

filtered = df[
    df["country"].isin(countries)
    & df["arm"].isin(arms)
].copy()

filtered["completion_rate"] = (
    filtered["completed"]
    / filtered["records"].replace(0, float("nan"))
    * 100
)

# Portfolio metrics
st.divider()
st.subheader("Clinical Trial Portfolio")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Clinical Trials", filtered["trial_id"].nunique())
c2.metric("Countries", filtered["country"].nunique())
c3.metric("Treatment Arms", filtered["arm"].nunique())

records = filtered["records"].sum()
completed = filtered["completed"].sum()

rate = completed / records * 100 if records else 0

c4.metric("Completion Rate", f"{rate:.2f}%")

# Trial comparison
fig = px.bar(
    filtered,
    x="trial_id",
    y="completion_rate",
    color="arm",
    hover_data=["country", "records", "completed"],
    title="Completion Rate by Clinical Trial",
    labels={
        "trial_id": "Clinical Trial",
        "completion_rate": "Completion Rate (%)",
        "arm": "Treatment Arm"
    },
    text_auto=".2f"
)

st.plotly_chart(fig, use_container_width=True)

# Country and arm comparisons
left, right = st.columns(2)

country_df = filtered.groupby(
    "country", as_index=False
)[["records", "completed"]].sum()

country_df["completion_rate"] = (
    country_df["completed"]
    / country_df["records"].replace(0, float("nan"))
    * 100
)

country_chart = px.bar(
    country_df,
    x="country",
    y="completion_rate",
    color="country",
    title="Country-wise Completion Rate",
    text_auto=".2f"
)

left.plotly_chart(
    country_chart,
    use_container_width=True
)

arm_df = filtered.groupby(
    "arm", as_index=False
)[["records", "completed"]].sum()

arm_df["completion_rate"] = (
    arm_df["completed"]
    / arm_df["records"].replace(0, float("nan"))
    * 100
)

arm_chart = px.bar(
    arm_df,
    x="arm",
    y="completion_rate",
    color="arm",
    title="Treatment Arm Comparison",
    text_auto=".2f"
)

right.plotly_chart(
    arm_chart,
    use_container_width=True
)

# Portfolio details
st.subheader("Clinical Portfolio Details")

st.dataframe(
    filtered.round(2),
    use_container_width=True,
    hide_index=True
)

st.download_button(
    "Download Portfolio Report",
    filtered.to_csv(index=False),
    file_name="clinical_portfolio.csv",
    mime="text/csv"
)

# Data product catalog
st.divider()
st.subheader("Unity Catalog — Data Product Directory")

catalog_df = pd.DataFrame([
    ["Bronze", "Raw synthetic clinical records"],
    ["Silver", "Validated clinical records"],
    ["Gold", "Aggregated clinical analytics"],
    ["Quarantine", "Rejected and invalid records"],
    ["Quality", "Data quality and validation metrics"]
], columns=["Table", "Description"])

st.dataframe(
    catalog_df,
    use_container_width=True,
    hide_index=True
)

# AI integration
st.divider()
st.subheader("Claude AI & MCP Integration")

st.markdown("""
The clinical data product also exposes three
read-only analytical tools through a custom
Python MCP server:

- **data_quality** — Data validation metrics
- **trial_summary** — Individual trial analytics
- **portfolio_summary** — Portfolio-level analytics

These tools have been successfully tested
using Claude Desktop.
""")

with st.expander("System Architecture"):
    st.code("""
Synthetic Clinical Data
         |
Databricks / PySpark
         |
Delta Lake - Medallion Architecture
         |
Unity Catalog
         |
Databricks SQL Connector
         |
    Python Data Tools
      /          \\
Streamlit      MCP Server
Dashboard          |
              Claude Desktop
    """, language="text")

st.caption(
    "Synthetic data only. Not intended for "
    "clinical or medical decision-making."
)
