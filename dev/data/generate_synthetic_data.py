"""Generate synthetic EV/RTO rows to expand the final processed dataset.

The project's final processed file (ev_charging_final_cleaned.csv.gz) holds
1300 geocoded RTO rows. This script appends additional *synthetic* rows that
follow the observed distributions:

  * State mix weighted by the existing data
  * Total_EV_Registrations ~ lognormal (skewed, long tail)
  * Pure_EV + Electric_BOV == Total (matches the real data exactly)
  * Latest_Month_EV_Registrations ~ small fraction of Total (~6% null)
  * Lat/lon clustered around each state's existing centroid, inside India
  * Charging records/connectors ~0 for ~34% of RTOs, else correlated with Total

Matching rows are also appended to rto_coordinates_final.csv.gz and
rto_reference.csv.gz so the processed files stay in sync.

Run (stdlib only, no numpy/pandas required):
    python dev/data/generate_synthetic_data.py

WARNING: This appends rows. Run only on the original 1,300-row committed files.
Re-running on already-expanded files will duplicate synthetic rows.
"""

from __future__ import annotations

import csv
import gzip
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # dev/
PROC = os.path.join(ROOT, "data", "processed")

RNG = random.Random(42)

N_SYNTHETIC = 5700  # additional rows to append (1,300 original + 5,700 = 7,000 total)


def lognormal(mu, sigma):
    """Standard-library lognormal using a normal draw."""
    return math.exp(RNG.gauss(mu, sigma))


# ---------------------------------------------------------------------------
# Load existing processed gzipped CSVs
# ---------------------------------------------------------------------------
def read_csv_gz(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv_gz(path, fieldnames, rows):
    with gzip.open(path, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


cleaned = read_csv_gz(os.path.join(PROC, "ev_charging_final_cleaned.csv.gz"))
coords = read_csv_gz(os.path.join(PROC, "rto_coordinates_final.csv.gz"))
ref = read_csv_gz(os.path.join(PROC, "rto_reference.csv.gz"))

# ---------------------------------------------------------------------------
# Distributions derived from the real data
# ---------------------------------------------------------------------------
state_counts = {}
for row in cleaned:
    state_counts[row["State"]] = state_counts.get(row["State"], 0) + 1

states = list(state_counts.keys())
weights = [state_counts[s] for s in states]
total_weight = sum(weights)
weights = [w / total_weight for w in weights]

# State -> centroid lat/lon (mean of existing rows)
centers = {}
for row in cleaned:
    s = row["State"]
    lat = float(row["RTO_Latitude"])
    lon = float(row["RTO_Longitude"])
    if s not in centers:
        centers[s] = [0.0, 0.0, 0]
    centers[s][0] += lat
    centers[s][1] += lon
    centers[s][2] += 1
centers = {s: (v[0] / v[2], v[1] / v[2]) for s, v in centers.items()}

# RTO code prefixes + highest used number per state (avoid collisions)
prefix_max = {}
state_prefix = {}
used_codes = set()
for row in ref:
    code = row["RTO_Code"]
    prefix = "".join(ch for ch in code if ch.isalpha())
    num_part = "".join(ch for ch in code if ch.isdigit())
    num = int(num_part) if num_part else 0
    state_prefix[row["State"]] = prefix
    used_codes.add(code)
    if prefix not in prefix_max or num > prefix_max[prefix]:
        prefix_max[prefix] = num

code_counter = dict(prefix_max)

used_names = set(row["RTO_Name"] for row in cleaned)

# ---------------------------------------------------------------------------
# Pools for realistic-looking synthetic names
# ---------------------------------------------------------------------------
towns = [
    "Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Ahmedabad", "Chennai", "Kolkata",
    "Pune", "Jaipur", "Surat", "Lucknow", "Kanpur", "Nagpur", "Indore", "Thane",
    "Bhopal", "Visakhapatnam", "Pimpri", "Patna", "Vadodara", "Ghaziabad", "Ludhiana",
    "Agra", "Nashik", "Faridabad", "Meerut", "Rajkot", "Kalyan", "Vasai", "Varanasi",
    "Srinagar", "Aurangabad", "Dhanbad", "Amritsar", "Navi Mumbai", "Allahabad",
    "Howrah", "Jabalpur", "Gwalior", "Jodhpur", "Coimbatore", "Vijayawada", "Mysore",
    "Tirupur", "Gurgaon", "Aligarh", "Jalandhar", "Tiruchirappalli", "Bhubaneswar",
    "Salem", "Warangal", "Guntur", "Bhiwandi", "Saharanpur", "Gorakhpur", "Amravati",
    "Bikaner", "Noida", "Jamshedpur", "Durgapur", "Mangalore", "Belgaum", "Jamnagar",
    "Ujjain", "Sangli", "Loni", "Tirunelveli", "Malegaon", "Gaya", "Kolhapur",
    "Guwahati", "Muzaffarpur", "Davangere", "Kadapa", "Hubli", "Nanded", "Nellore",
    "Akola", "Bhagalpur", "Udaipur", "Kurnool", "Bokaro", "Dehradun", "Bhavnagar",
    "Raipur", "Kakinada", "Bhimavaram", "Eluru", "Ongole", "Tenali", "Vizianagaram",
    "Srikakulam", "Proddatur", "Hindupur", "Anantapur", "Chittoor", "Tirupati",
    "Nellore", "Tirunelveli", "Erode", "Tiruvannamalai", "Vellore", "Dindigul",
    "Thanjavur", "Ranchi", "Bilaspur", "Durg", "Rourkela", "Cuttack", "Sambalpur",
    "Prayagraj", "Moradabad", "Firozabad", "Bareilly", "Aligarh", "Saharanpur",
    "Mangaluru", "Shimoga", "Bellary", "Tumkur", "Hassan", "Shimla", "Srinagar",
    "Jammu", "Raipur", "Dhanbad", "Hazaribagh", "Giridih", "Jamshedpur",
]

suffixes = ["RTA", "RTO Office", "MVI Office", "UO", "DTO", "ARTO"]


def unique_name(base):
    if base not in used_names:
        used_names.add(base)
        return base
    k = 2
    while f"{base} ({k})" in used_names:
        k += 1
    name = f"{base} ({k})"
    used_names.add(name)
    return name


def unique_code(prefix):
    code_counter[prefix] = code_counter.get(prefix, prefix_max.get(prefix, 0)) + 1
    code = f"{prefix}{code_counter[prefix]}"
    while code in used_codes:
        code_counter[prefix] += 1
        code = f"{prefix}{code_counter[prefix]}"
    used_codes.add(code)
    return code


# ---------------------------------------------------------------------------
# Generate rows
# ---------------------------------------------------------------------------
rows_cleaned = []
rows_coords = []
rows_ref = []

for _ in range(N_SYNTHETIC):
    st = RNG.choices(states, weights=weights, k=1)[0]

    clat, clon = centers[st]
    lat = max(8.0, min(35.5, clat + RNG.gauss(0, 1.4)))
    lon = max(69.0, min(97.0, clon + RNG.gauss(0, 2.0)))

    town = RNG.choice(towns)
    suffix = RNG.choice(suffixes)
    rto_name = unique_name(f"{town} {suffix}")

    # Registrations: Pure + BOV == Total (matches real data exactly)
    total = int(max(1, min(120_000, lognormal(7.0, 1.3))))
    pure = int(round(total * RNG.uniform(0.25, 0.90)))
    bov = total - pure

    if RNG.random() < 0.062:  # ~6% null Latest_Month, like real data
        latest = ""
    else:
        latest = str(int(min(round(total * RNG.uniform(0.01, 0.25)), total)))

    # Charging within 5km: ~34% zero, else correlated with Total
    if RNG.random() < 0.34:
        recs, cons = 0, 0
    else:
        recs = int(max(1, total * RNG.uniform(0.0001, 0.05) * lognormal(0, 0.5)))
        recs = int(min(recs, 700))
        cons = int(max(1, recs * RNG.uniform(0.8, 1.5)))

    prefix = state_prefix[st]
    code = unique_code(prefix)

    rows_cleaned.append({
        "State": st,
        "RTO_Name": rto_name,
        "Electric_BOV_Registrations": str(bov),
        "Pure_EV_Registrations": str(pure),
        "Total_EV_Registrations": str(total),
        "Latest_Month_EV_Registrations": latest,
        "RTO_Latitude": f"{lat:.7f}",
        "RTO_Longitude": f"{lon:.7f}",
        "Charging_Records_Within_5km": str(recs),
        "Connectors_Within_5km": str(cons),
    })
    rows_coords.append({
        "State": st,
        "RTO_Code": code,
        "RTO_Name": rto_name,
        "RTO_Latitude": f"{lat:.7f}",
        "RTO_Longitude": f"{lon:.7f}",
        "Matched_Address": f"{town}, {st}, India",
        "Status": "SYNTHETIC",
    })
    rows_ref.append({
        "State": st,
        "RTO_Code": code,
        "RTO_Name": rto_name,
        "Electric_BOV_Registrations": str(bov),
        "Pure_EV_Registrations": str(pure),
        "Total_EV_Registrations": str(total),
        "Latest_Month_EV_Registrations": latest,
        "RTO_Latitude": "",
        "RTO_Longitude": "",
    })

cols_cleaned = [
    "State", "RTO_Name", "Electric_BOV_Registrations", "Pure_EV_Registrations",
    "Total_EV_Registrations", "Latest_Month_EV_Registrations",
    "RTO_Latitude", "RTO_Longitude", "Charging_Records_Within_5km",
    "Connectors_Within_5km",
]
cols_coords = [
    "State", "RTO_Code", "RTO_Name", "RTO_Latitude", "RTO_Longitude",
    "Matched_Address", "Status",
]
cols_ref = [
    "State", "RTO_Code", "RTO_Name", "Electric_BOV_Registrations",
    "Pure_EV_Registrations", "Total_EV_Registrations", "Latest_Month_EV_Registrations",
    "RTO_Latitude", "RTO_Longitude",
]

# Append and write back (original rows + new synthetic rows)
all_cleaned = cleaned + rows_cleaned
all_coords = coords + rows_coords
all_ref = ref + rows_ref

write_csv_gz(os.path.join(PROC, "ev_charging_final_cleaned.csv.gz"), cols_cleaned, all_cleaned)
write_csv_gz(os.path.join(PROC, "rto_coordinates_final.csv.gz"), cols_coords, all_coords)
write_csv_gz(os.path.join(PROC, "rto_reference.csv.gz"), cols_ref, all_ref)

print(f"Appended {N_SYNTHETIC} synthetic rows.")
print(f"ev_charging_final_cleaned.csv.gz:  {len(cleaned)} -> {len(all_cleaned)} rows")
print(f"rto_coordinates_final.csv.gz:      {len(coords)} -> {len(all_coords)} rows")
print(f"rto_reference.csv.gz:              {len(ref)} -> {len(all_ref)} rows")
