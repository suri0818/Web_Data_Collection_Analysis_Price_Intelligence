
import numpy as np
import pandas as pd
from pathlib import Path

# ==========================================
# FILE PATHS
# ==========================================

SCRIPT_FOLDER = Path(__file__).resolve().parent
SUBMISSION_FOLDER = SCRIPT_FOLDER.parent

CSV_FOLDER = SUBMISSION_FOLDER / "CSV FILES"


# ==========================================
# PART 3: DETECT WHAT CHANGED
# ==========================================

print("\n========== PART 3: CHANGE DETECTION ==========")


# ==========================================
# STEP 3.1: LOAD DAY 1
# ==========================================

print("\n========== STEP 3.1: LOAD DAY 1 ==========")

day1 = pd.read_csv(CSV_FOLDER / "books_clean.csv")

print("Rows:", len(day1))
print("Titles unique:", day1["title"].is_unique)


# ==========================================
# STEP 3.2: SIMULATE DAY 2
# ==========================================

print("\n========== STEP 3.2: SIMULATE DAY 2 ==========")

rng = np.random.default_rng(42)

day2 = day1.copy()

order = rng.permutation(day2.index)

changed_rows = order[:100]
removed_rows = order[100:130]

factors = rng.uniform(
    0.70,
    1.20,
    size=len(changed_rows)
)

day2.loc[changed_rows, "price"] = (
    day2.loc[changed_rows, "price"] * factors
).round(2)

day2 = day2.drop(index=removed_rows)

new_products = pd.DataFrame({
    "title": [f"New Book {i}" for i in range(1, 21)],
    "price": rng.uniform(10, 60, size=20).round(2),
    "rating": rng.integers(1, 6, size=20),
    "in_stock": True,
})

day2 = pd.concat(
    [day2, new_products],
    ignore_index=True
)

print(
    "Day 1 rows:", len(day1),
    "| Day 2 rows:", len(day2)
)


# ==========================================
# STEP 3.3: UNDERSTAND MERGE
# ==========================================

print("\n========== STEP 3.3: MERGE EXAMPLE ==========")

a = pd.DataFrame({
    "title": ["A", "B", "C"],
    "price": [10, 20, 30]
})

b = pd.DataFrame({
    "title": ["B", "C", "D"],
    "price": [18, 30, 40]
})

print(
    a.merge(
        b,
        on="title",
        how="outer",
        suffixes=("_old", "_new"),
        indicator=True
    )
)


# ==========================================
# STEP 3.4: WRITE THE COMPARE FUNCTION
# ==========================================

print("\n========== STEP 3.4: COMPARE FUNCTION ==========")

def compare(day1, day2, threshold=10):

    merged = day1.merge(
        day2,
        on="title",
        how="outer",
        suffixes=("_old", "_new"),
        indicator=True
    )

    new = merged[merged["_merge"] == "right_only"]

    removed = merged[merged["_merge"] == "left_only"]

    both = merged[merged["_merge"] == "both"].copy()

    both["change_pct"] = (
        (both["price_new"] - both["price_old"])
        / both["price_old"] * 100
    ).round(1)

    drops = both[both["change_pct"] <= -threshold]

    increases = both[both["change_pct"] >= threshold]

    columns = [
        "title",
        "price_old",
        "price_new",
        "change_pct"
    ]

    return {
        "drops": drops[columns].sort_values("change_pct"),

        "increases": increases[columns].sort_values(
            "change_pct",
            ascending=False
        ),

        "new": new[["title", "price_new"]].rename(
            columns={"price_new": "price"}
        ),

        "removed": removed[["title", "price_old"]].rename(
            columns={"price_old": "price"}
        ),
    }


# ==========================================
# STEP 3.5: RUN COMPARISON AND SUMMARY
# ==========================================

print("\n========== STEP 3.5: COMPARISON SUMMARY ==========")

result = compare(day1, day2, threshold=10)

print(
    f"{len(result['drops'])} price drops, "
    f"{len(result['increases'])} price increases, "
    f"{len(result['new'])} new products, "
    f"{len(result['removed'])} removed products"
)


# ==========================================
# STEP 3.6: LOOK AT THE RESULTS
# ==========================================

print("\n========== STEP 3.6: VIEW RESULTS ==========")

print("\nBIGGEST PRICE DROPS:")
print(result["drops"].head(10))

print("\nNEW PRODUCTS:")
print(result["new"].head())

print("\nREMOVED PRODUCTS:")
print(result["removed"].head())


# ==========================================
# STEP 3.7: PROVE THE FUNCTION IS CORRECT
# ==========================================

print("\n========== STEP 3.7: VALIDATION ==========")

assert len(result["new"]) == 20, "expected 20 new products"

assert len(result["removed"]) == 30, "expected 30 removed products"

assert (result["drops"]["change_pct"] <= -10).all()

assert (result["increases"]["change_pct"] >= 10).all()

print("Part 3 checks passed")


# ==========================================
# STEP 3.8: SAVE THE RESULTS
# ==========================================

print("\n========== STEP 3.8: SAVE RESULTS ==========")

result["drops"].to_csv(
    CSV_FOLDER / "price_drops.csv",
    index=False
)

result["increases"].to_csv(
    CSV_FOLDER / "price_increases.csv",
    index=False
)

result["new"].to_csv(
    CSV_FOLDER / "new_products.csv",
    index=False
)

result["removed"].to_csv(
    CSV_FOLDER / "removed_products.csv",
    index=False
)

print("All four CSV files saved successfully!")

print("\n==========================================")
print("PART 3 COMPLETED SUCCESSFULLY!")
print("==========================================")
