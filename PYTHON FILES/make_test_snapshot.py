
import glob
from pathlib import Path
from datetime import date, timedelta

import numpy as np
import pandas as pd


# ==========================================
# FOLDER PATHS
# ==========================================

SCRIPT_FOLDER = Path(__file__).resolve().parent
SUBMISSION_FOLDER = SCRIPT_FOLDER.parent
CSV_FOLDER = SUBMISSION_FOLDER / "CSV FILES"


# ==========================================
# LOAD ORIGINAL CLEAN DATA
# ==========================================

clean_file = CSV_FOLDER / "books_clean.csv"

if not clean_file.exists():
    raise FileNotFoundError("books_clean.csv not found!")

day1 = pd.read_csv(clean_file)

print("Original clean data:", len(day1), "rows")


# ==========================================
# CREATE BASELINE SNAPSHOT
# ==========================================

files = sorted(
    glob.glob(str(CSV_FOLDER / "books_20*.csv"))
)

if files:
    latest = Path(files[-1])
    baseline_date = date.fromisoformat(
        latest.stem.replace("books_", "")
    )
else:
    baseline_date = date.today()

baseline_file = CSV_FOLDER / f"books_{baseline_date}.csv"

day1.to_csv(baseline_file, index=False)

print("Baseline snapshot created:", baseline_file.name)


# ==========================================
# CREATE NEXT DAY SNAPSHOT
# ==========================================

rng = np.random.default_rng(42)

day2 = day1.copy()

order = rng.permutation(day2.index)

# Select 100 products for price changes
changed_rows = order[:100]

# Select 30 products for removal
removed_rows = order[100:130]


# ==========================================
# CHANGE PRODUCT PRICES
# ==========================================

factors = rng.uniform(
    0.70,
    1.20,
    size=len(changed_rows)
)

day2.loc[changed_rows, "price"] = (
    day2.loc[changed_rows, "price"] * factors
).round(2)


# ==========================================
# REMOVE 30 PRODUCTS
# ==========================================

day2 = day2.drop(index=removed_rows)


# ==========================================
# ADD 20 NEW PRODUCTS
# ==========================================

new_products = pd.DataFrame({

    "title": [
        f"New Book {i}" for i in range(1, 21)
    ],

    "price": rng.uniform(
        10, 60, size=20
    ).round(2),

    "rating": rng.integers(
        1, 6, size=20
    ),

    "in_stock": True,

})


day2 = pd.concat(
    [day2, new_products],
    ignore_index=True
)


# ==========================================
# SAVE NEXT DAY SNAPSHOT
# ==========================================

next_date = baseline_date + timedelta(days=1)

future_file = CSV_FOLDER / f"books_{next_date}.csv"

day2.to_csv(future_file, index=False)


# ==========================================
# FINAL OUTPUT
# ==========================================

print("\nSNAPSHOT GENERATION COMPLETED")

print("Baseline:", baseline_file.name)
print("New snapshot:", future_file.name)

print("Day 1 rows:", len(day1))
print("Day 2 rows:", len(day2))

print("Products removed:", len(removed_rows))
print("Products added:", len(new_products))

print("\nBoth snapshots saved successfully!")
