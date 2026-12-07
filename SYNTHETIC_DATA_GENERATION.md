# Synthetic EV/RTO Data Generation

## Overview

The final processed dataset (`ev_charging_final_cleaned.csv.gz`) originally contained only **1,300 RTO rows**, which was too small for robust analysis. This project appended synthetic EV charging / RTO rows to bring the main cleaned file to **7,000 rows** (~5.4× the original), keeping all linked processed files in sync.

## Files modified

| File | Before | After | Purpose |
|------|--------|-------|---------|
| `dev/data/processed/ev_charging_final_cleaned.csv.gz` | 1,300 | **7,000** | Core RTO-level dataset (registrations, lat/lon, charging within 5km) |
| `dev/data/processed/rto_coordinates_final.csv.gz` | 1,300 | **7,000** | Geocoded RTO coordinates + address match metadata |
| `dev/data/processed/rto_reference.csv.gz` | 1,378 | **7,078** | RTO reference (registration columns, lat/lon left blank) |
| `dev/data/generate_synthetic_data.py` | — | created | Reproducible generator script (stdlib-only) |
| `dev/data/visualize_ev_data.py` | — | created | Visualization script producing PNG charts + HTML maps |

## Generator script

**`dev/data/generate_synthetic_data.py`** — uses only the Python standard library (no numpy/pandas required). Run with:

```bash
python dev/data/generate_synthetic_data.py
```

It reads the original committed gzipped CSVs, appends **5,700 synthetic rows** (1,300 original + 5,700 = **7,000 total**), and writes all three CSVs back gzipped. Synthetic rows are marked `Status = SYNTHETIC` in the coordinates file so they remain distinguishable from real geocoded rows.

> **Warning:** This appends rows. Run only on the original 1,300-row committed files. Re-running on already-expanded files will duplicate synthetic rows.

## Distributions used (derived from the real data)

| Field | How it's generated |
|-------|-------------------|
| **State** | Weighted by existing state row counts (all 36 states/UTs preserved) |
| **RTO_Name** | Real Indian town + suffix pool (`RTA`, `RTO Office`, `MVI Office`, `UO`, `DTO`, `ARTO`), de-duplicated with `(N)` suffixes |
| **RTO_Code** | State prefix + incrementing number, checked against existing codes to avoid collisions (e.g. `PB287`, `JK65`, `MP161`) |
| **Lat / Lon** | Clustered around each state's existing centroid (`±1.4° lat`, `±2.0° lon`), clipped inside India bounds (8–35.5° N, 69–97° E) |
| **Total_EV_Registrations** | Lognormal draw `exp(N(7.0, 1.3))`, clipped to [1, 120,000] — produces a skewed long-tail like the real data |
| **Pure_EV / Electric_BOV** | Pure = `Total × U(0.25, 0.90)`; BOV = `Total − Pure` |
| **Latest_Month_EV_Registrations** | `Total × U(0.01, 0.25)`; ~6.2% left blank (matching the original null rate) |
| **Charging records / Connectors within 5km** | ~34% are zero (matching the original zero-charging rate); otherwise correlated with Total |

## Invariants preserved (verified programmatically)

All of the following hold for every row, synthetic and original alike:

1. `Total_EV_Registrations = Electric_BOV_Registrations + Pure_EV_Registrations` — exactly, for all 7,000 rows.
2. `Latest_Month_EV_Registrations ≤ Total_EV_Registrations` (for non-null rows).
3. Lat/lon inside India bounds.
4. RTO codes unique across all rows.
5. Zero-charging RTO rate ≈ 34%, matching the originals.
6. `rto_reference.csv` leaves `RTO_Latitude` / `RTO_Longitude` blank for synthetic rows, consistent with the original reference file's convention.

## Visualizations generated

**`dev/data/visualize_ev_data.py`** produces the following in `outputs/visualizations/`:

| File | Type | What it shows |
|------|------|---------------|
| `ev_registrations_by_state.png` | PNG | Top 15 states/UTs by total EV registrations |
| `registrations_distribution.png` | PNG | Distribution of registrations per RTO |
| `registrations_vs_connectors.png` | PNG | Registrations vs. charging connectors within 5 km (real vs synthetic) |
| `ev_per_connector_by_state.png` | PNG | Top 15 states by EVs per connector — infrastructure gap |
| `rto_locations_map.html` | HTML | Interactive Plotly map — all 7,000 RTOs colored/sized by registrations |
| `rto_locations_folium.html` | HTML | Folium map with toggleable Real vs Synthetic RTO layers |

Run with:
```bash
python dev/data/visualize_ev_data.py
```
Requires: `pandas`, `matplotlib`, `seaborn`, `plotly`, `folium`.

## Reproducing / adjusting

- Change `N_SYNTHETIC` in `dev/data/generate_synthetic_data.py` to grow/shrink the dataset.
- To regenerate from clean originals, first restore the original committed files, then re-run the script.
- The `outputs/reports/*` audit and report files document the original pipeline run and were intentionally left untouched.
