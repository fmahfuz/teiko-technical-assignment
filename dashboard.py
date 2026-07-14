import streamlit as st
import pandas as pd
import plotly.express as px


st.title("Immune Cell Population Analysis Dashboard")


# -----------------------------
# Load outputs
# -----------------------------

summary = pd.read_csv(
    "output/summary_table.csv"
)

results = pd.read_csv(
    "output/significant_results.csv"
)


baseline = pd.read_csv(
    "output/baseline_summary.csv"
)


# -----------------------------
# Part 2
# -----------------------------

st.header("Cell Population Frequencies")


sample = st.selectbox(
    "Select Sample",
    summary["sample"].unique()
)


sample_data = summary[
    summary["sample"] == sample
]


fig = px.bar(
    sample_data,
    x="population",
    y="percentage",
    title=f"Cell Frequencies: {sample}",
    labels={
        "percentage": "Frequency (%)"
    }
)


st.plotly_chart(fig)


# -----------------------------
# Part 3
# -----------------------------

st.header(
    "Responder vs Non-Responder Statistical Results"
)


st.dataframe(results)


# -----------------------------
# Part 4
# -----------------------------

st.header(
    "Baseline Analysis"
)


st.dataframe(baseline)
