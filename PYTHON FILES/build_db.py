
import pandas as pd
import numpy as np

from pathlib import Path
from db_tools import DB_FILE, get_conn


# Project folder paths
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "CSV FILES"

HISTORY_FILE = CSV_DIR / "price_history_14days.csv"


# Database schema
SCHEMA = """
CREATE TABLE sources (
    source_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    url TEXT
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id INTEGER NOT NULL REFERENCES sources(source_id),
    name TEXT NOT NULL,
    rating INTEGER,
    UNIQUE (source_id, name)
);

CREATE TABLE price_history (
    price_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    price REAL NOT NULL,
    in_stock INTEGER,
    scraped_date TEXT NOT NULL,
    UNIQUE (product_id, scraped_date)
);

CREATE INDEX idx_history_date
ON price_history(scraped_date);
"""


# Website URLs
URLS = {
    "books": "https://books.toscrape.com",
    "laptops": "https://webscraper.io/test-sites/e-commerce/static",
    "tablets": "https://webscraper.io/test-sites/e-commerce/static"
}


def create_database():
    """Create a fresh SQLite database."""

    if DB_FILE.exists():
        DB_FILE.unlink()

    conn = get_conn()
    conn.executescript(SCHEMA)
    conn.commit()

    return conn


def clean_value(value):
    """Convert pandas and numpy values into SQLite-compatible values."""

    if pd.isna(value):
        return None

    if isinstance(value, (bool, np.bool_)):
        return int(value)

    if isinstance(value, np.integer):
        return int(value)

    if isinstance(value, np.floating):
        return float(value)

    return value


def load_history(conn, history, urls):
    """Insert sources, products and price history."""

    cur = conn.cursor()

    # 1. Insert website sources
    for name, url in urls.items():

        cur.execute(
            """
            INSERT OR IGNORE INTO sources (name, url)
            VALUES (?, ?)
            """,
            (name, url)
        )

    source_ids = dict(
        cur.execute(
            "SELECT name, source_id FROM sources"
        ).fetchall()
    )

    # 2. Insert unique products
    products = history.drop_duplicates(
        ["source", "product_name"]
    )

    cur.executemany(
        """
        INSERT OR IGNORE INTO products
        (source_id, name, rating)
        VALUES (?, ?, ?)
        """,
        [
            (
                source_ids[row.source],
                row.product_name,
                clean_value(row.rating)
            )
            for row in products.itertuples()
        ]
    )

    # Get product IDs
    product_ids = {
        (source_id, name): product_id
        for product_id, source_id, name in
        cur.execute(
            "SELECT product_id, source_id, name FROM products"
        ).fetchall()
    }

    # 3. Insert daily price history
    cur.executemany(
        """
        INSERT OR IGNORE INTO price_history
        (product_id, price, in_stock, scraped_date)
        VALUES (?, ?, ?, ?)
        """,
        [
            (
                product_ids[
                    (source_ids[row.source], row.product_name)
                ],
                float(row.price),
                clean_value(row.in_stock),
                row.scraped_date
            )
            for row in history.itertuples()
        ]
    )

    conn.commit()


def main():

    print("\nBUILDING SQLITE DATABASE")
    print("-" * 45)

    # Check history file
    if not HISTORY_FILE.exists():
        raise FileNotFoundError(
            f"History file not found: {HISTORY_FILE}"
        )

    # Read generated price history
    history = pd.read_csv(HISTORY_FILE)

    print("History rows:", len(history))
    print(
        "Total days:",
        history["scraped_date"].nunique()
    )

    # Create database
    conn = create_database()

    # Load data into database
    load_history(conn, history, URLS)

    # Display database table counts
    print("\nDATABASE TABLE DETAILS")
    print("-" * 45)

    for table in [
        "sources",
        "products",
        "price_history"
    ]:

        count = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        print(f"{table}: {count} rows")

    conn.close()

    print("\nDatabase created successfully!")
    print("Database location:", DB_FILE)


if __name__ == "__main__":
    main()
