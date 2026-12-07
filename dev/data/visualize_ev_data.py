"""
Visualize the EV/RTO dataset (7,000 RTO rows).

Reads the gzipped CSVs from dev/data/processed/ and saves PNG charts
plus an interactive HTML map to outputs/visualizations/.

Prerequisites:
    pip install pandas matplotlib seaborn plotly folium

Run:
    python dev/data/visualize_ev_data.py
"""

from __future__ import annotations

import gzip
import os

import folium
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns
from plotly.subplots import make_subplots

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # dev/
REPO = os.path.dirname(ROOT)  # repo root
PROC = os.path.join(ROOT, "data", "processed")
OUT = os.path.join(REPO, "outputs", "visualizations")
os.makedirs(OUT, exist_ok=True)

plt.rcParams["figure.dpi"] = 120
sns.set_style("whitegrid")


def read_csv_gz(path: str) -> pd.DataFrame:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return pd.read_csv(f)


# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
cleaned = read_csv_gz(os.path.join(PROC, "ev_charging_final_cleaned.csv.gz"))
coords = read_csv_gz(os.path.join(PROC, "rto_coordinates_final.csv.gz"))
summary = read_csv_gz(os.path.join(PROC, "state_registration_connector_summary.csv.gz"))

print(f"Loaded {len(cleaned)} RTO rows across {cleaned['State'].nunique()} states/UTs")

# ---------------------------------------------------------------------------
# 1. Bar chart — Total EV registrations by state (top 15)
# ---------------------------------------------------------------------------
state_agg = (
    cleaned.groupby("State")["Total_EV_Registrations"]
    .sum()
    .sort_values(ascending=False)
    .head(15)
    .reset_index()
)

plt.figure(figsize=(12, 6))
sns.barplot(data=state_agg, x="Total_EV_Registrations", y="State", hue="State", palette="viridis", legend=False)
plt.title("Top 15 States/UTs by Total EV Registrations (7,000 RTOs)")
plt.xlabel("Total EV Registrations")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "ev_registrations_by_state.png"), bbox_inches="tight")
plt.close()

# ---------------------------------------------------------------------------
# 2. Histogram — distribution of Total EV registrations per RTO
# ---------------------------------------------------------------------------
plt.figure(figsize=(10, 5))
sns.histplot(cleaned["Total_EV_Registrations"], bins=50, kde=True, color="steelblue")
plt.title("Distribution of Total EV Registrations per RTO")
plt.xlabel("Total EV Registrations")
plt.ylabel("Number of RTOs")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "registrations_distribution.png"), bbox_inches="tight")
plt.close()

# ---------------------------------------------------------------------------
# 3. Scatter — EV registrations vs charging connectors within 5km
# ---------------------------------------------------------------------------
plot_df = cleaned.copy()
plot_df["Is_Synthetic"] = plot_df["RTO_Name"].str.contains(r"\(", regex=True)

plt.figure(figsize=(9, 6))
sns.scatterplot(
    data=plot_df,
    x="Total_EV_Registrations",
    y="Connectors_Within_5km",
    hue="Is_Synthetic",
    alpha=0.6,
    palette={True: "orange", False: "steelblue"},
)
plt.xscale("log")
plt.yscale("log")
plt.title("EV Registrations vs Charging Connectors Within 5 km")
plt.xlabel("Total EV Registrations (log scale)")
plt.ylabel("Connectors Within 5 km (log scale)")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "registrations_vs_connectors.png"), bbox_inches="tight")
plt.close()

# ---------------------------------------------------------------------------
# 4. Bar — EV per connector by state (infrastructure gap)
# ---------------------------------------------------------------------------
summary_sorted = summary.sort_values("EV_per_Connector", ascending=False).head(15)

plt.figure(figsize=(12, 6))
sns.barplot(data=summary_sorted, x="EV_per_Connector", y="State", hue="State", palette="rocket_r", legend=False)
plt.title("Top 15 States/UTs by EVs per Connector (Infrastructure Gap)")
plt.xlabel("EVs per Connector")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "ev_per_connector_by_state.png"), bbox_inches="tight")
plt.close()

# ---------------------------------------------------------------------------
# 5. Interactive map — RTO locations colored by registrations (Plotly)
# ---------------------------------------------------------------------------
map_df = cleaned.dropna(subset=["RTO_Latitude", "RTO_Longitude"]).copy()
map_df["Is_Synthetic"] = map_df["RTO_Name"].str.contains(r"\(", regex=True)

fig = px.scatter_map(
    map_df,
    lat="RTO_Latitude",
    lon="RTO_Longitude",
    color="Total_EV_Registrations",
    size="Total_EV_Registrations",
    hover_name="RTO_Name",
    hover_data=["State", "Pure_EV_Registrations", "Connectors_Within_5km"],
    color_continuous_scale="Viridis",
    zoom=3.5,
    height=700,
)
fig.update_layout(
    map_style="carto-positron",
    title="RTO Locations Across India — Colored by Total EV Registrations",
    margin=dict(l=0, r=0, t=40, b=0),
)
fig.write_html(os.path.join(OUT, "rto_locations_map.html"))
print("Saved interactive map -> outputs/visualizations/rto_locations_map.html")

# ---------------------------------------------------------------------------
# 6. Folium map — real vs synthetic RTOs (layered)
# ---------------------------------------------------------------------------
m = folium.Map(location=[22.0, 79.0], zoom_start=5, tiles="CartoDB positron")

real_group = folium.FeatureGroup(name="Real RTOs").add_to(m)
synth_group = folium.FeatureGroup(name="Synthetic RTOs").add_to(m)

for _, row in coords.iterrows():
    status = row.get("Status", "REAL")
    group = synth_group if status == "SYNTHETIC" else real_group
    folium.CircleMarker(
        location=[row["RTO_Latitude"], row["RTO_Longitude"]],
        radius=4,
        color="orange" if status == "SYNTHETIC" else "blue",
        fill=True,
        fill_opacity=0.6,
        popup=f"{row['RTO_Name']} ({row['State']}) — {status}",
    ).add_to(group)

folium.LayerControl().add_to(m)
m.save(os.path.join(OUT, "rto_locations_folium.html"))
print("Saved Folium map -> outputs/visualizations/rto_locations_folium.html")

print("\nAll visualizations saved to:", OUT)
