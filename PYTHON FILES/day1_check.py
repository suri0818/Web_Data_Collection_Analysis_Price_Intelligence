
import pandas as pd

from db_tools import q
from standardise import SITES, load_site


print("\nDATABASE VALIDATION")
print("-" * 45)


# 1. Check number of websites
sources_in_db = q("""
    SELECT COUNT(*) AS n
    FROM sources
""").loc[0, "n"]

assert sources_in_db == len(SITES), (
    "The number of websites in the database is wrong"
)

print("Website count matches:", sources_in_db)


# 2. Check products without price history
orphans = q("""
    SELECT COUNT(*) AS n
    FROM products p
    WHERE NOT EXISTS (
        SELECT 1
        FROM price_history h
        WHERE h.product_id = p.product_id
    )
""").loc[0, "n"]

assert orphans == 0, (
    "Some products have no price history"
)

print("Products without history:", orphans)


# 3. Check each website against its own latest date
for source in SITES:

    real = load_site(source)[
        ["product_name", "price", "scraped_date"]
    ]

    # Get latest date for this particular website
    latest_date = real["scraped_date"].max()

    in_db = q("""
        SELECT
            p.name AS product_name,
            h.price AS db_price
        FROM price_history h
        JOIN products p
            ON p.product_id = h.product_id
        JOIN sources s
            ON s.source_id = p.source_id
        WHERE s.name = ?
          AND h.scraped_date = ?
    """, params=(source, latest_date))

    # Compare actual prices with database prices
    check = real.merge(
        in_db,
        on="product_name",
        how="left"
    )

    # Check missing products
    assert check["db_price"].notna().all(), (
        f"{source}: Some products are missing from the database"
    )

    # Check price accuracy
    assert (
        (check["price"] - check["db_price"]).abs() < 0.01
    ).all(), (
        f"{source}: Prices do not match"
    )

    print(
        source,
        "matches your real snapshot:",
        len(check),
        "products"
    )


print("\nDay 1 checks passed!")
print("Database validation completed successfully.")
