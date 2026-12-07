"""
Generate additional images required for the AAT Project Report.
Creates: correlation heatmap, boxplots, pie chart, histogram, and
a combined EDA dashboard figure following the DEV-AAT report template.
"""

import os
import gzip
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
PROC = os.path.join(ROOT, "dev", "data", "processed")
OUT = os.path.join(ROOT, "outputs", "report_images")
os.makedirs(OUT, exist_ok=True)

sns.set_style("whitegrid")
plt.rcParams["font.family"] = "Times New Roman"
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["axes.labelsize"] = 12
plt.rcParams["xtick.labelsize"] = 10
plt.rcParams["ytick.labelsize"] = 10


def read_csv_gz(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def to_int(v):
    try:
        return int(float(v))
    except (ValueError, TypeError):
        return 0


def to_float(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return None


# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
cleaned = read_csv_gz(os.path.join(PROC, "ev_charging_final_cleaned.csv.gz"))

df = pd.DataFrame([
    {
        "State": r["State"],
        "RTO_Name": r["RTO_Name"],
        "Electric_BOV_Registrations": to_int(r["Electric_BOV_Registrations"]),
        "Pure_EV_Registrations": to_int(r["Pure_EV_Registrations"]),
        "Total_EV_Registrations": to_int(r["Total_EV_Registrations"]),
        "Latest_Month_EV_Registrations": to_float(r["Latest_Month_EV_Registrations"]),
        "RTO_Latitude": float(r["RTO_Latitude"]),
        "RTO_Longitude": float(r["RTO_Longitude"]),
        "Charging_Records_Within_5km": to_int(r["Charging_Records_Within_5km"]),
        "Connectors_Within_5km": to_int(r["Connectors_Within_5km"]),
    }
    for r in cleaned
])

print(f"Loaded {len(df)} RTO rows across {df['State'].nunique()} states/UTs")

# ---------------------------------------------------------------------------
# 1. CORRELATION HEATMAP (Multivariate Analysis)
# ---------------------------------------------------------------------------
corr_cols = [
    "Electric_BOV_Registrations",
    "Pure_EV_Registrations",
    "Total_EV_Registrations",
    "Latest_Month_EV_Registrations",
    "Charging_Records_Within_5km",
    "Connectors_Within_5km",
]
corr = df[corr_cols].corr()

plt.figure(figsize=(10, 8))
sns.heatmap(
    corr,
    annot=True,
    fmt=".2f",
    cmap="RdYlGn",
    center=0,
    square=True,
    linewidths=0.5,
    cbar_kws={"shrink": 0.8},
    annot_kws={"size": 11, "weight": "bold"},
)
plt.title("Correlation Heatmap — EV Registrations & Charging Infrastructure", pad=20)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig_correlation_heatmap.png"), dpi=150, bbox_inches="tight")
plt.close()
print("Saved: fig_correlation_heatmap.png")

# ---------------------------------------------------------------------------
# 2. BOXPLOTS — Univariate distribution of numerical variables
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
box_vars = [
    ("Total_EV_Registrations", "Total EV Registrations"),
    ("Pure_EV_Registrations", "Pure EV Registrations"),
    ("Electric_BOV_Registrations", "Electric BOV Registrations"),
    ("Latest_Month_EV_Registrations", "Latest Month Registrations"),
    ("Connectors_Within_5km", "Connectors Within 5 km"),
    ("Charging_Records_Within_5km", "Charging Records Within 5 km"),
]
for ax, (col, title) in zip(axes.flat, box_vars):
    data = df[col].dropna()
    sns.boxplot(x=data, ax=ax, color="steelblue", width=0.6)
    ax.set_title(title)
    ax.set_xlabel("")
plt.suptitle("Univariate Boxplots — Distribution of Key Numerical Variables", fontsize=16, y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig_univariate_boxplots.png"), dpi=150, bbox_inches="tight")
plt.close()
print("Saved: fig_univariate_boxplots.png")

# ---------------------------------------------------------------------------
# 3. PIE CHART — EV Category distribution (Pure EV vs BOV)
# ---------------------------------------------------------------------------
total_pure = df["Pure_EV_Registrations"].sum()
total_bov = df["Electric_BOV_Registrations"].sum()
labels = ["Pure EV Registrations", "Electric BOV Registrations"]
sizes = [total_pure, total_bov]
colors = ["#2ecc71", "#e74c3c"]

plt.figure(figsize=(8, 8))
wedges, texts, autotexts = plt.pie(
    sizes,
    labels=labels,
    colors=colors,
    autopct="%1.1f%%",
    startangle=90,
    counterclock=False,
    wedgeprops={"edgecolor": "white", "linewidth": 2},
    textprops={"fontsize": 12},
)
for autotext in autotexts:
    autotext.set_color("white")
    autotext.set_weight("bold")
plt.title("EV Category Distribution — Pure EV vs Electric BOV", fontsize=16, pad=20)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig_ev_category_pie.png"), dpi=150, bbox_inches="tight")
plt.close()
print("Saved: fig_ev_category_pie.png")

# ---------------------------------------------------------------------------
# 4. HISTOGRAM — Total EV Registrations distribution
# ---------------------------------------------------------------------------
plt.figure(figsize=(10, 6))
sns.histplot(df["Total_EV_Registrations"], bins=50, kde=True, color="steelblue", edgecolor="black")
plt.axvline(df["Total_EV_Registrations"].mean(), color="red", linestyle="--", linewidth=2, label=f"Mean: {df['Total_EV_Registrations'].mean():.0f}")
plt.axvline(df["Total_EV_Registrations"].median(), color="green", linestyle="--", linewidth=2, label=f"Median: {df['Total_EV_Registrations'].median():.0f}")
plt.title("Distribution of Total EV Registrations per RTO", fontsize=16, pad=20)
plt.xlabel("Total EV Registrations")
plt.ylabel("Number of RTOs")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig_registrations_histogram.png"), dpi=150, bbox_inches="tight")
plt.close()
print("Saved: fig_registrations_histogram.png")

# ---------------------------------------------------------------------------
# 5. BAR CHART — EV per Connector by State (Infrastructure Gap)
# ---------------------------------------------------------------------------
state_gap = df.groupby("State").agg(
    EV_Registrations=("Total_EV_Registrations", "sum"),
    Total_Connectors=("Connectors_Within_5km", "sum"),
).reset_index()
state_gap["EV_per_Connector"] = state_gap["EV_Registrations"] / state_gap["Total_Connectors"].replace(0, np.nan)
state_gap = state_gap.sort_values("EV_per_Connector", ascending=False).head(15)

plt.figure(figsize=(12, 7))
bars = plt.bar(
    range(len(state_gap)),
    state_gap["EV_per_Connector"],
    color="crimson",
    edgecolor="black",
)
plt.xticks(range(len(state_gap)), state_gap["State"], rotation=45, ha="right")
plt.ylabel("EVs per Connector")
plt.title("Top 15 States/UTs by EVs per Connector (Infrastructure Gap)", fontsize=16, pad=20)
for i, v in enumerate(state_gap["EV_per_Connector"]):
    plt.text(i, v + max(state_gap["EV_per_Connector"]) * 0.02, f"{v:.1f}", ha="center", fontsize=9, rotation=0)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig_ev_per_connector_gap.png"), dpi=150, bbox_inches="tight")
plt.close()
print("Saved: fig_ev_per_connector_gap.png")

# ---------------------------------------------------------------------------
# 6. GROUPED BAR — Pure EV vs BOV by Top 10 States (Bivariate)
# ---------------------------------------------------------------------------
top_states = df.groupby("State")["Total_EV_Registrations"].sum().sort_values(ascending=False).head(10).index
state_cat = df[df["State"].isin(top_states)].groupby("State").agg(
    Pure=("Pure_EV_Registrations", "sum"),
    BOV=("Electric_BOV_Registrations", "sum"),
).reindex(top_states)

x = np.arange(len(state_cat))
width = 0.35
plt.figure(figsize=(12, 7))
plt.bar(x - width / 2, state_cat["Pure"], width, label="Pure EV", color="#2ecc71", edgecolor="black")
plt.bar(x + width / 2, state_cat["BOV"], width, label="Electric BOV", color="#e74c3c", edgecolor="black")
plt.xticks(x, state_cat.index, rotation=45, ha="right")
plt.ylabel("Number of Registrations")
plt.title("Pure EV vs Electric BOV Registrations — Top 10 States", fontsize=16, pad=20)
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig_pure_vs_bov_states.png"), dpi=150, bbox_inches="tight")
plt.close()
print("Saved: fig_pure_vs_bov_states.png")

# ---------------------------------------------------------------------------
# 7. SCATTER — EV Registrations vs Connectors (Bivariate, all states colored)
# ---------------------------------------------------------------------------
plt.figure(figsize=(10, 8))
scatter = plt.scatter(
    df["Total_EV_Registrations"],
    df["Connectors_Within_5km"],
    c=df["Total_EV_Registrations"],
    cmap="viridis",
    alpha=0.6,
    s=40,
    edgecolors="black",
    linewidth=0.3,
)
plt.colorbar(scatter, label="Total EV Registrations")
plt.xscale("log")
plt.yscale("log")
plt.title("EV Registrations vs Charging Connectors Within 5 km", fontsize=16, pad=20)
plt.xlabel("Total EV Registrations (log scale)")
plt.ylabel("Connectors Within 5 km (log scale)")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig_ev_vs_connectors_scatter.png"), dpi=150, bbox_inches="tight")
plt.close()
print("Saved: fig_ev_vs_connectors_scatter.png")

# ---------------------------------------------------------------------------
# 8. LINE CHART — Top 10 states EV registrations trend (by registration magnitude)
# ---------------------------------------------------------------------------
state_sorted = df.groupby("State")["Total_EV_Registrations"].sum().sort_values(ascending=False).head(10)
plt.figure(figsize=(12, 7))
plt.plot(
    range(len(state_sorted)),
    state_sorted.values,
    marker="o",
    linewidth=2,
    markersize=8,
    color="#3498db",
)
plt.xticks(range(len(state_sorted)), state_sorted.index, rotation=45, ha="right")
plt.ylabel("Total EV Registrations")
plt.title("Top 10 States/UTs by Total EV Registrations", fontsize=16, pad=20)
for i, v in enumerate(state_sorted.values):
    plt.text(i, v + max(state_sorted.values) * 0.02, f"{v:,}", ha="center", fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig_top10_states_line.png"), dpi=150, bbox_inches="tight")
plt.close()
print("Saved: fig_top10_states_line.png")

print()
print("All report images generated in:", OUT)
