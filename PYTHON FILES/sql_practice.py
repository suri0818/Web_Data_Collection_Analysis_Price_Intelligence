
import pandas as pd
from db_tools import q

pd.set_option("display.width", 150)
pd.set_option("display.max_columns", 20)


# C1: Count products of each website
print("\n1. PRODUCTS COUNT BY WEBSITE")

print(q("""
    SELECT s.name AS source, COUNT(*) AS products
    FROM products p
    JOIN sources s ON s.source_id = p.source_id
    GROUP BY s.name
"""))


# C2: Find the latest prices
print("\n2. LATEST PRODUCT PRICES")

latest = q("""
    SELECT s.name AS source,
           p.name AS product,
           h.price,
           h.scraped_date
    FROM price_history h
    JOIN products p ON p.product_id = h.product_id
    JOIN sources s ON s.source_id = p.source_id
    WHERE h.scraped_date = (
        SELECT MAX(scraped_date) FROM price_history
    )
    ORDER BY h.price DESC
    LIMIT 10
""")

print(latest)


# C3: Get price history of one product
print("\n3. ONE PRODUCT PRICE HISTORY")

if not latest.empty:
    product = latest.loc[0, "product"]

    one_history = q("""
        SELECT h.scraped_date, h.price
        FROM price_history h
        JOIN products p ON p.product_id = h.product_id
        WHERE p.name = ?
        ORDER BY h.scraped_date
    """, params=(product,))

    print("Product:", product)
    print(one_history)


# C4: Average price of each website, day by day
print("\n4. DAILY AVERAGE PRICE")

daily = q("""
    SELECT h.scraped_date,
           s.name AS source,
           ROUND(AVG(h.price), 2) AS avg_price,
           COUNT(*) AS products
    FROM price_history h
    JOIN products p ON p.product_id = h.product_id
    JOIN sources s ON s.source_id = p.source_id
    GROUP BY h.scraped_date, s.name
    ORDER BY h.scraped_date, s.name
""")

print(daily.head(4))
print(daily.tail(4))


# C5: Compare first day with last day
print("\n5. BIGGEST PRICE DROPS")

dates = q("""
    SELECT DISTINCT scraped_date
    FROM price_history
    ORDER BY scraped_date
""")["scraped_date"].tolist()

first_day = dates[0]
last_day = dates[-1]

print("Comparing:", first_day, "and", last_day)

drops = q("""
    SELECT s.name AS source,
           p.name AS product,
           a.price AS old_price,
           b.price AS new_price,
           ROUND(
               (b.price - a.price) / a.price * 100, 1
           ) AS change_pct
    FROM price_history a
    JOIN price_history b
        ON b.product_id = a.product_id
    JOIN products p
        ON p.product_id = a.product_id
    JOIN sources s
        ON s.source_id = p.source_id
    WHERE a.scraped_date = ?
      AND b.scraped_date = ?
    ORDER BY change_pct
    LIMIT 8
""", params=(first_day, last_day))

print(drops)


# C6: Find new products
print("\n6. NEW PRODUCTS")

new_products = q("""
    SELECT s.name AS source,
           p.name AS product,
           MIN(h.scraped_date) AS first_seen
    FROM products p
    JOIN sources s ON s.source_id = p.source_id
    JOIN price_history h ON h.product_id = p.product_id
    GROUP BY s.name, p.name
    HAVING MIN(h.scraped_date) >
        (SELECT MIN(scraped_date) FROM price_history)
    ORDER BY first_seen DESC
    LIMIT 5
""")

print(new_products)

how_many = q("""
    SELECT COUNT(*) AS new_products
    FROM (
        SELECT p.product_id
        FROM products p
        JOIN price_history h ON h.product_id = p.product_id
        GROUP BY p.product_id
        HAVING MIN(h.scraped_date) >
            (SELECT MIN(scraped_date) FROM price_history)
    )
""")

print("Total new products:")
print(how_many)


# C7: Four SQL queries of our own

# Query 1: Cheapest five laptops
print("\n7. CHEAPEST FIVE LAPTOPS")

print(q("""
    SELECT p.name AS product, h.price
    FROM price_history h
    JOIN products p ON p.product_id = h.product_id
    JOIN sources s ON s.source_id = p.source_id
    WHERE s.name = 'laptops'
      AND h.scraped_date = (
          SELECT MAX(scraped_date)
          FROM price_history
          WHERE product_id IN (
              SELECT p2.product_id
              FROM products p2
              JOIN sources s2 ON s2.source_id = p2.source_id
              WHERE s2.name = 'laptops'
          )
      )
    ORDER BY h.price ASC
    LIMIT 5
"""))


# Query 2: Lowest, highest and average price by website
print("\n8. PRICE SUMMARY BY WEBSITE")

print(q("""
    SELECT s.name AS source,
           MIN(h.price) AS lowest_price,
           MAX(h.price) AS highest_price,
           ROUND(AVG(h.price), 2) AS average_price
    FROM price_history h
    JOIN products p ON p.product_id = h.product_id
    JOIN sources s ON s.source_id = p.source_id
    GROUP BY s.name
"""))


# Query 3: Products with price increases above 15%
print("\n9. PRODUCTS WITH PRICE INCREASE ABOVE 15%")

print(q("""
    SELECT s.name AS source,
           p.name AS product,
           ROUND(
               (last.price - first.price) / first.price * 100, 2
           ) AS change_pct
    FROM price_history first
    JOIN price_history last
        ON first.product_id = last.product_id
    JOIN products p ON p.product_id = first.product_id
    JOIN sources s ON s.source_id = p.source_id
    WHERE first.scraped_date = (
        SELECT MIN(scraped_date)
        FROM price_history
    )
    AND last.scraped_date = (
        SELECT MAX(scraped_date)
        FROM price_history
    )
    AND last.price > first.price * 1.15
    ORDER BY change_pct DESC
"""))


# Query 4: Out-of-stock books on the latest books date
print("\n10. OUT OF STOCK BOOKS")

print(q("""
    SELECT p.name AS product, h.scraped_date
    FROM price_history h
    JOIN products p ON p.product_id = h.product_id
    JOIN sources s ON s.source_id = p.source_id
    WHERE s.name = 'books'
      AND h.scraped_date = (
          SELECT MAX(h2.scraped_date)
          FROM price_history h2
          JOIN products p2 ON p2.product_id = h2.product_id
          JOIN sources s2 ON s2.source_id = p2.source_id
          WHERE s2.name = 'books'
      )
      AND h.in_stock = 0
"""))

print("\nSQL PRACTICE COMPLETED!")
