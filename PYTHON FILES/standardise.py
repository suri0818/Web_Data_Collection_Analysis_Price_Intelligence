
import numpy as np
import pandas as pd
from datetime import date
from pathlib import Path


# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "CSV FILES"


# Website details and CSV column mappings
SITES = {
    "books": {
        "file": CSV_DIR / "books_clean.csv",
        "url": "https://books.toscrape.com",
        "columns": {
            "title": "product_name",
            "price": "price",
            "rating": "rating",
            "in_stock": "in_stock"
        }
    },

    "laptops": {
        "file": CSV_DIR / "laptops.csv",
        "url": "https://webscraper.io/test-sites/e-commerce/static",
        "columns": {
            "name": "product_name",
            "price": "price"
        }
    },

    "tablets": {
        "file": CSV_DIR / "tablets.csv",
        "url": "https://webscraper.io/test-sites/e-commerce/static",
        "columns": {
            "name": "product_name",
            "price": "price"
        }
    }
}


# Common columns for all websites
STANDARD_COLUMNS = [
    "source",
    "product_name",
    "price",
    "rating",
    "in_stock",
    "scraped_date"
]


def standardise(df, source, column_map):
    """Convert one website's data into the common format."""

    df = df.rename(columns=column_map)

    # Add optional columns if they are missing
    for column in ["rating", "in_stock"]:
        if column not in df.columns:
            df[column] = None

    # Convert scraped date
    if "scraped_at" in df.columns:
        df["scraped_date"] = pd.to_datetime(
            df["scraped_at"], errors="coerce"
        ).dt.strftime("%Y-%m-%d")

        df["scraped_date"] = df["scraped_date"].fillna(
            date.today().isoformat()
        )
    else:
        df["scraped_date"] = date.today().isoformat()

    # Clean price and convert it into numeric format
    df["price"] = pd.to_numeric(
        df["price"].astype(str).str.replace(
            r"[^0-9.]", "", regex=True
        ),
        errors="coerce"
    )

    # Clean product names
    df["product_name"] = df["product_name"].astype(str).str.strip()

    # Convert rating into numeric format
    df["rating"] = pd.to_numeric(
        df["rating"], errors="coerce"
    ).astype("Int64")

    # Add website name
    df["source"] = source

    # Remove invalid rows and duplicates
    df = df.dropna(subset=["product_name", "price"])
    df = df[df["product_name"] != ""]
    df = df[df["price"] > 0]

    df = df.drop_duplicates(
        subset="product_name"
    )

    return df[STANDARD_COLUMNS].reset_index(drop=True)


def load_site(source):
    """Read one website CSV and standardise it."""

    site = SITES[source]

    df = pd.read_csv(site["file"])

    return standardise(
        df,
        source,
        site["columns"]
    )


def simulate_history(snapshot, days=14, seed=1):
    """Generate simulated price history ending with real prices."""

    if snapshot.empty:
        raise ValueError("Snapshot contains no product data.")

    if days < 6:
        raise ValueError("Please use at least 6 days.")

    rng = np.random.default_rng(seed)

    n = len(snapshot)

    last_day = pd.to_datetime(
        snapshot["scraped_date"]
    ).max()

    dates = [
        (last_day - pd.Timedelta(days=d)).strftime("%Y-%m-%d")
        for d in range(days - 1, -1, -1)
    ]

    # Small random price movements
    moves = (
        rng.normal(0, 0.02, size=(n, days))
        * (rng.random((n, days)) < 0.08)
    )

    walk = np.cumsum(moves, axis=1)

    factor = np.exp(
        walk - walk[:, [-1]]
    )

    # Permanent price drops for 10% of products
    for i in rng.choice(n, size=n // 10, replace=False):
        change_day = rng.integers(4, days - 1)

        factor[i, :change_day] *= (
            1 / (1 - rng.uniform(0.10, 0.30))
        )

    # Permanent price rises for 5% of products
    for i in rng.choice(n, size=n // 20, replace=False):
        change_day = rng.integers(4, days - 1)

        factor[i, :change_day] *= (
            1 / (1 + rng.uniform(0.10, 0.25))
        )

    # New products during the period
    first_day = np.zeros(n, dtype=int)

    for i in rng.choice(n, size=n // 20, replace=False):
        first_day[i] = rng.integers(5, days - 1)

    frames = []

    for d, date_text in enumerate(dates):

        day = snapshot.copy()

        day["price"] = (
            snapshot["price"].to_numpy() * factor[:, d]
        ).round(2)

        day["scraped_date"] = date_text

        frames.append(
            day[first_day <= d]
        )

    return pd.concat(
        frames,
        ignore_index=True
    )


def main():

    all_data = []

    print("\nSTANDARDISING WEBSITE DATA")
    print("-" * 45)

    for source in SITES:

        table = load_site(source)

        all_data.append(table)

        print(f"\n{source.upper()}")
        print("Rows and columns:", table.shape)
        print(table.head(3))
        print()

    # Combine all website data
    combined = pd.concat(
        all_data,
        ignore_index=True
    )

    # Save standardised data
    output_file = CSV_DIR / "standardised_products.csv"

    combined.to_csv(
        output_file,
        index=False
    )

    print("\nCOMBINED DATA")
    print("-" * 45)
    print("Total products:", len(combined))
    print("Columns:", list(combined.columns))
    print("Saved:", output_file)

    # Generate 14-day history for each website
    history_data = []

    print("\nGENERATING 14-DAY PRICE HISTORY")
    print("-" * 45)

    for index, source in enumerate(SITES):

        snapshot = load_site(source)

        history = simulate_history(
            snapshot,
            days=14,
            seed=index + 1
        )

        history_data.append(history)

        print(
            source,
            "| Products:", len(snapshot),
            "| History rows:", len(history),
            "| Days:", history["scraped_date"].nunique()
        )

    # Combine all history
    full_history = pd.concat(
        history_data,
        ignore_index=True
    )

    history_file = CSV_DIR / "price_history_14days.csv"

    full_history.to_csv(
        history_file,
        index=False
    )

    print("\nPRICE HISTORY COMPLETED")
    print("Total history rows:", len(full_history))
    print("Total days:", full_history["scraped_date"].nunique())
    print("Saved:", history_file)


if __name__ == "__main__":
    main()
