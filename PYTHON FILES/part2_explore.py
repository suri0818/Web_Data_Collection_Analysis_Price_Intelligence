
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# FILE PATHS
# ==========================================

SCRIPT_FOLDER = Path(__file__).resolve().parent
SUBMISSION_FOLDER = SCRIPT_FOLDER.parent

CSV_FOLDER = SUBMISSION_FOLDER / "CSV FILES"
HTML_FOLDER = SUBMISSION_FOLDER / "HTML FILES"

HTML_FOLDER.mkdir(exist_ok=True)

# ==========================================
# PART 2: DATA EXPLORATION AND VISUALIZATION
# ==========================================

print("\n========== PART 2: DATA EXPLORATION ==========")

# STEP 2.0: LOAD CLEAN DATA

clean = pd.read_csv(CSV_FOLDER / "books_clean.csv")

print("\nClean data loaded successfully!")
print("Data shape:", clean.shape)


# ==========================================
# STEP 2.1: QUESTION 1
# What is the price distribution?
# ==========================================

print("\n========== STEP 2.1: PRICE DISTRIBUTION ==========")

print(clean["price"].describe())

fig = px.histogram(
    clean,
    x="price",
    nbins=30,
    title="Distribution of Book Prices"
)

fig.update_layout(
    xaxis_title="Price (£)",
    yaxis_title="Number of Books"
)

fig.write_html(HTML_FOLDER / "q1_price_distribution.html")
fig.show()


# ==========================================
# STEP 2.2: QUESTION 2
# What is the average price for each rating?
# ==========================================

print("\n========== STEP 2.2: AVERAGE PRICE BY RATING ==========")

avg = (
    clean.groupby("rating")["price"]
    .mean()
    .round(2)
    .reset_index()
)

print(avg)

fig = px.bar(
    avg,
    x="rating",
    y="price",
    title="Average Price by Star Rating"
)

fig.update_layout(
    xaxis_title="Star Rating",
    yaxis_title="Average Price (£)"
)

fig.write_html(HTML_FOLDER / "q2_price_by_rating.html")
fig.show()


# ==========================================
# STEP 2.3: QUESTION 3
# What share of books is in stock?
# ==========================================

print("\n========== STEP 2.3: STOCK SHARE ==========")

share = (
    clean["in_stock"]
    .value_counts(normalize=True)
    .mul(100)
    .round(1)
)

print(share)

labels = share.index.map({
    True: "In stock",
    False: "Out of stock"
})

fig = px.pie(
    values=share.values,
    names=labels,
    title="Share of Books in Stock"
)

fig.write_html(HTML_FOLDER / "q3_stock_share.html")
fig.show()


# ==========================================
# STEP 2.4: QUESTION 4
# Which 10 books are the most expensive?
# ==========================================

print("\n========== STEP 2.4: TOP 10 EXPENSIVE BOOKS ==========")

top10 = clean.nlargest(10, "price")[["title", "price"]]

print(top10)

fig = px.bar(
    top10.sort_values("price"),
    x="price",
    y="title",
    orientation="h",
    title="The 10 Most Expensive Books"
)

fig.update_layout(
    xaxis_title="Price (£)",
    yaxis_title="Book Title"
)

fig.write_html(HTML_FOLDER / "q4_top10_expensive.html")
fig.show()


# ==========================================
# PART 2 COMPLETED
# ==========================================

print("\n==========================================")
print("ALL FOUR CHARTS CREATED SUCCESSFULLY!")
print("==========================================")

print("\nCharts saved in:")
print(HTML_FOLDER)
