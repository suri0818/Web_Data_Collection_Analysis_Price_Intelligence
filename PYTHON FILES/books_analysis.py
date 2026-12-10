
import pandas as pd
from pathlib import Path


# ==========================================
# LOAD SCRAPED BOOKS DATA
# ==========================================

PROJECT_FOLDER = Path(__file__).resolve().parent.parent

CSV_FILE = PROJECT_FOLDER / "CSV FILES" / "books.csv"

df = pd.read_csv(CSV_FILE)


# ==========================================
# EXERCISE 1: CHEAPEST AND PRICIEST BOOKS
# ==========================================

cheapest = df.sort_values("price").iloc[0]
priciest = df.sort_values("price").iloc[-1]

print("========== CHEAPEST BOOK ==========")
print("Title:", cheapest["title"])
print("Price:", cheapest["price"])

print("\n========== PRICIEST BOOK ==========")
print("Title:", priciest["title"])
print("Price:", priciest["price"])


# ==========================================
# EXERCISE 2: FIVE-STAR BOOKS
# ==========================================

five_star = df[df["rating"] == 5]

print("\n========== FIVE STAR BOOKS ==========")
print("Total Five-Star Books:", len(five_star))

print("\nFive-Star Book Names:")
print(five_star["title"].to_string(index=False))


# ==========================================
# FINAL SUMMARY
# ==========================================

print("\n========== FINAL SUMMARY ==========")

print("Total Books:", len(df))
print("Cheapest Price:", df["price"].min())
print("Highest Price:", df["price"].max())
print("Five-Star Books:", len(five_star))
