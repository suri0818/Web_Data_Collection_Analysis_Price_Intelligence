
import pandas as pd


# ==========================================
# CLEAN DATA FUNCTION
# ==========================================

def clean_data(df):

    df = df.copy()

    # Remove extra spaces
    df["title"] = df["title"].str.strip()

    # Remove missing values
    df = df.dropna(subset=["title", "price"])

    # Remove duplicate titles
    df = df.drop_duplicates(subset="title")

    # Remove invalid prices
    df = df[df["price"] > 0]

    # Convert data types
    df["price"] = df["price"].astype(float)
    df["rating"] = df["rating"].astype(int)
    df["in_stock"] = df["in_stock"].astype(bool)

    return df.reset_index(drop=True)


# ==========================================
# COMPARE FUNCTION
# ==========================================

def compare(day1, day2, threshold=10):

    merged = day1.merge(
        day2,
        on="title",
        how="outer",
        suffixes=("_old", "_new"),
        indicator=True
    )

    # Find new products
    new = merged[merged["_merge"] == "right_only"]

    # Find removed products
    removed = merged[merged["_merge"] == "left_only"]

    # Find products available in both snapshots
    both = merged[merged["_merge"] == "both"].copy()

    # Calculate percentage price change
    both["change_pct"] = (
        (both["price_new"] - both["price_old"])
        / both["price_old"] * 100
    ).round(1)

    # Find price drops and increases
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
        )
    }
