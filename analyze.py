import pandas as pd
import sqlite3
import os

from scipy.stats import mannwhitneyu
import matplotlib.pyplot as plt
import seaborn as sns


# ------------------------------------
# Setup
# ------------------------------------

os.makedirs("output", exist_ok=True)

conn = sqlite3.connect("cell_count.db")


cell_types = [
    "b_cell",
    "cd8_t_cell",
    "cd4_t_cell",
    "nk_cell",
    "monocyte"
]


# ------------------------------------
# Load data from SQLite
# ------------------------------------

samples = pd.read_sql_query(
    """
    SELECT *
    FROM samples
    """,
    conn
)


cell_counts = pd.read_sql_query(
    """
    SELECT
        sample,
        population,
        count
    FROM cell_counts
    """,
    conn
)


# Convert cell counts from long to wide format

cell_wide = cell_counts.pivot(
    index="sample",
    columns="population",
    values="count"
).reset_index()


# Combine metadata and cell counts

df = samples.merge(
    cell_wide,
    on="sample"
)


# ------------------------------------
# Part 2:
# Cell population frequency summary
# ------------------------------------

summary_long = cell_counts.copy()


total_counts = (
    summary_long
    .groupby("sample")["count"]
    .sum()
    .reset_index()
    .rename(columns={"count": "total_count"})
)


summary = summary_long.merge(
    total_counts,
    on="sample"
)


summary["percentage"] = (
    summary["count"] /
    summary["total_count"] * 100
).round(2)


summary = summary[
    [
        "sample",
        "total_count",
        "population",
        "count",
        "percentage"
    ]
]


summary.to_csv(
    "output/summary_table.csv",
    index=False
)


print("Part 2 completed: summary_table.csv created")


# ------------------------------------
# Part 3:
# Statistical Analysis
# ------------------------------------

analysis_df = df[
    (df["condition"] == "melanoma") &
    (df["treatment"] == "miraclib") &
    (df["sample_type"] == "PBMC") &
    (df["response"].notna())
].copy()


analysis_df["total_count"] = (
    analysis_df[cell_types]
    .sum(axis=1)
)


analysis_long = analysis_df.melt(
    id_vars=[
        "sample",
        "response"
    ],
    value_vars=cell_types,
    var_name="population",
    value_name="count"
)


analysis_long["total_count"] = (
    analysis_long["sample"]
    .map(
        analysis_df
        .set_index("sample")["total_count"]
    )
)


analysis_long["percentage"] = (
    analysis_long["count"] /
    analysis_long["total_count"] * 100
).round(2)


# Mann Whitney U tests

results = []


for population in cell_types:

    responders = analysis_long[
        (analysis_long["population"] == population) &
        (analysis_long["response"] == "yes")
    ]["percentage"]


    non_responders = analysis_long[
        (analysis_long["population"] == population) &
        (analysis_long["response"] == "no")
    ]["percentage"]


    stat, p_value = mannwhitneyu(
        responders,
        non_responders,
        alternative="two-sided"
    )


    results.append(
        {
            "population": population,
            "p_value": round(p_value, 6),
            "significant": "Yes"
            if p_value < 0.05
            else "No"
        }
    )


results_df = pd.DataFrame(results)


results_df.to_csv(
    "output/significant_results.csv",
    index=False
)


print("Part 3 completed: significant_results.csv created")


# Boxplot

plt.figure(figsize=(10, 6))


sns.boxplot(
    data=analysis_long,
    x="population",
    y="percentage",
    hue="response"
)


plt.title(
    "Immune Cell Frequencies: Responders vs Non-Responders"
)

plt.ylabel(
    "Relative Frequency (%)"
)

plt.xlabel(
    "Immune Population"
)

plt.xticks(rotation=45)

plt.tight_layout()


plt.savefig(
    "output/immune_population_boxplot.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


print("Boxplot created")


# ------------------------------------
# Part 4:
# Baseline melanoma analysis
# ------------------------------------

baseline_df = df[
    (df["condition"] == "melanoma") &
    (df["time_from_treatment_start"] == 0)
].copy()


project_counts = (
    baseline_df
    .groupby("project")
    .size()
    .reset_index(name="sample_count")
)


response_counts = (
    baseline_df
    .groupby("response")
    .size()
    .reset_index(name="count")
)


sex_counts = (
    baseline_df
    .groupby("sex")
    .size()
    .reset_index(name="count")
)


avg_b_cells = baseline_df[
    (baseline_df["sex"] == "M") &
    (baseline_df["response"] == "yes")
]["b_cell"].mean()


baseline_summary = pd.DataFrame(
    {
        "metric": [
            "average_b_cells_male_responders_time0"
        ],
        "value": [
            round(avg_b_cells, 2)
        ]
    }
)


baseline_summary.to_csv(
    "output/baseline_summary.csv",
    index=False
)


project_counts.to_csv(
    "output/project_counts.csv",
    index=False
)


response_counts.to_csv(
    "output/response_counts.csv",
    index=False
)


sex_counts.to_csv(
    "output/sex_counts.csv",
    index=False
)


print("Part 4 completed: baseline outputs created")


conn.close()

print("Analysis pipeline completed successfully!")