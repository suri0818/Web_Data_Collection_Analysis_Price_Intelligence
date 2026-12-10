# Web Data Collection, Analysis and Price Intelligence

## 1. Project Overview

This project demonstrates an end-to-end data collection, data cleaning, data analysis and price intelligence workflow using Python.

The project includes web scraping, data cleaning, exploratory data analysis, price change detection, data standardization, SQLite database management, SQL queries, interactive visualizations and automated report generation.

Different datasets such as books, laptops, tablets, quotes, countries, hockey teams and Oscar films were collected and processed.

The main focus is analyzing product data and tracking price changes across different websites.

## 2. Tools and Technologies

- Python 3
- Pandas
- NumPy
- Requests
- BeautifulSoup
- Playwright
- SQLite
- SQL
- Plotly
- CSV
- HTML
- Visual Studio Code

## 3. Project Folder Structure

The project is organized into separate folders to manage datasets, Python scripts, reports and documentation.

```text
Web_Data_Collection_Analysis_Price_Intelligence/
│
├── CSV FILES/
│   ├── books.csv
│   ├── books_clean.csv
│   ├── books_2026-11-30.csv
│   ├── books_2026-12-01.csv
│   ├── books_2026-12-02.csv
│   ├── books_2026-12-03.csv
│   ├── books_2026-12-04.csv
│   ├── books_2026-12-05.csv
│   ├── books_2026-12-06.csv
│   ├── books_2026-12-10.csv
│   ├── countries.csv
│   ├── dynamic_quotes.csv
│   ├── hockey_teams.csv
│   ├── laptops.csv
│   ├── level5_books.csv
│   ├── new_products.csv
│   ├── oscar_films.csv
│   ├── price_drops.csv
│   ├── price_history_14days.csv
│   ├── price_increases.csv
│   ├── quotes.csv
│   ├── quotes_2026-11-30.csv
│   ├── quotes_2026-12-01.csv
│   ├── quotes_2026-12-10.csv
│   ├── removed_products.csv
│   ├── standardised_products.csv
│   └── tablets.csv
│
├── DOCUMENT FILES/
│   └── takeaways.txt
│
├── HTML FILES/
│   ├── chart1_trend.html
│   ├── chart2_index.html
│   ├── chart3_movers.html
│   ├── chart4_activity.html
│   ├── facts.json
│   ├── q1_price_distribution.html
│   ├── q2_price_by_rating.html
│   ├── q3_stock_share.html
│   ├── q4_top10_expensive.html
│   ├── report.html
│   └── summary.txt
│
├── PYTHON FILES/
│   ├── analysis_tools.py
│   ├── books_analysis.py
│   ├── build_db.py
│   ├── charts.py
│   ├── countries.py
│   ├── day1_check.py
│   ├── db_tools.py
│   ├── dynamic.py
│   ├── hockey.py
│   ├── insights.py
│   ├── laptops.py
│   ├── level5.py
│   ├── make_report.py
│   ├── make_test_snapshot.py
│   ├── oscar.py
│   ├── part1_clean.py
│   ├── part2_explore.py
│   ├── part3_changes.py
│   ├── part4_report.py
│   ├── prices.db
│   ├── sql_practice.py
│   ├── standardise.py
│   ├── tablets.py
│   ├── template.py
│   ├── try_charts.py
│   └── web_scraping.py
│
├── report_2026-12-05/
│   ├── drops.csv
│   ├── increases.csv
│   ├── new.csv
│   ├── removed.csv
│   └── summary.txt
│
├── report_2026-12-06/
│   ├── drops.csv
│   ├── increases.csv
│   ├── new.csv
│   ├── removed.csv
│   └── summary.txt
│
├── venv313/
├── README.md
└── requirements.txt
```

## 4. Part 1 – Web Data Collection and Scraping

Web scraping exercises were completed using Python, Requests, BeautifulSoup and Playwright.

The exercises included collecting data from different practice websites.

Datasets collected:

- Books
- Laptops
- Tablets
- Quotes
- Countries
- Hockey teams
- Oscar films
- Dynamic quotes

The collected data was saved in CSV files for further processing and analysis.

The Books to Scrape dataset was used for the main data cleaning and analysis workflow.

## 5. Part 2 – Data Cleaning, Analysis and Change Detection

### 5.1 Project Overview

This part demonstrates an end-to-end data analysis workflow using Python, Pandas, NumPy and Plotly.

The main objective is to clean book data, explore the dataset through interactive visualizations, identify changes between two data snapshots and generate automated comparison reports.

### 5.2 Data Cleaning

The original dataset contained 1,000 rows. After cleaning and removing one repeated title, the cleaned dataset contained 999 rows.

| File | Description |
|---|---|
| books.csv | Original book dataset |
| part1_clean.py | Loads, checks and cleans the book data |
| books_clean.csv | Final cleaned dataset |

Cleaning activities included:

- Checking data types and missing values.
- Identifying duplicate titles.
- Removing duplicate records.
- Cleaning invalid values and unwanted spaces.
- Validating positive prices.
- Validating ratings between 1 and 5.
- Checking stock availability.

Validation checks confirmed that titles are unique, prices are positive, ratings are valid and no missing values remain.

### 5.3 Data Exploration and Visualization

Four business questions were analyzed using Pandas and visualized using Plotly.

| File | Description |
|---|---|
| part2_explore.py | Performs data analysis and generates interactive charts |
| q1_price_distribution.html | Displays book price distribution |
| q2_price_by_rating.html | Displays average price by rating |
| q3_stock_share.html | Displays stock availability |
| q4_top10_expensive.html | Displays the 10 most expensive books |

**Analysis Findings**

1. Price Distribution: Book prices range from £10.00 to £59.99.
2. Average Price by Rating: Average prices are approximately £32 to £35 across five ratings. Rating 1 has the highest average price in the generated chart.
3. Stock Availability: 100% of the cleaned books are in stock.
4. Top 10 Expensive Books: The 10 most expensive books are priced close to £60, with the highest price reaching £59.99.

### 5.4 Change Detection

The `part3_changes.py` script compares datasets and identifies price changes, new products and removed products.

| File | Description |
|---|---|
| part3_changes.py | Compares datasets and identifies changes |
| price_drops.csv | Products with significant price drops |
| price_increases.csv | Products with significant price increases |
| new_products.csv | Newly added products |
| removed_products.csv | Products removed from the second dataset |

**Change Detection Results**

| Change Type | Number of Products |
|---|---:|
| Price Drops | 45 |
| Price Increases | 18 |
| New Products | 20 |
| Removed Products | 30 |

A 10% threshold was used to identify significant price changes.

### 5.5 Snapshot Comparison and Reporting

Reusable functions are maintained in `analysis_tools.py`.

| File | Description |
|---|---|
| analysis_tools.py | Contains reusable cleaning and comparison functions |
| part4_report.py | Compares the two newest dated snapshots and generates a report |
| make_test_snapshot.py | Creates a simulated snapshot for testing |

The workflow selects the two newest snapshots, cleans both datasets, compares products and generates a dated report folder.

Each report folder contains:

- drops.csv
- increases.csv
- new.csv
- removed.csv
- summary.txt

The latest completed report folder recorded during this project is `report_2026-12-06`.

The identical-snapshot test confirmed that two identical datasets produce zero changes.

**Note:** Simulated snapshots were used for testing the comparison workflow.

## 6. Part 3 – E-Commerce Price Data Standardization and Reporting

### 6.1 Project Overview

This part focuses on combining product data from different website CSV files into one common format, storing the data in an SQLite database, performing SQL analysis, creating interactive charts and generating an HTML report.

### 6.2 Data Standardization

The `standardise.py` script converts different website datasets into a common structure.

Standardized columns:

- source
- product_name
- price
- rating
- in_stock
- scraped_date

| Website | Products |
|---|---:|
| Books | 999 |
| Laptops | 52 |
| Tablets | 19 |
| **Total** | **1,070** |

Generated files:

| File | Description |
|---|---|
| standardise.py | Standardizes website datasets |
| standardised_products.csv | Combined standardized product data |
| price_history_14days.csv | Simulated price history |

The standardized dataset contains 1,070 products and 6 common columns.

Price history contains 14,555 records across 23 calendar days, covering the different date ranges available for each website.

### 6.3 SQLite Database

The standardized product data and price history were stored in an SQLite database.

The `build_db.py` script creates the database and stores the data in three tables.

| Table | Records |
|---|---:|
| sources | 3 |
| products | 1,070 |
| price_history | 14,555 |

Database file: `prices.db`

| File | Description |
|---|---|
| db_tools.py | Provides reusable database functions |
| build_db.py | Creates the SQLite database and inserts data |
| prices.db | SQLite database containing product and price history data |

### 6.4 SQL Queries and Analysis

The `sql_practice.py` script performs SQL-based analysis using the database.

The following 10 queries were completed:

1. Products count by website.
2. Latest product prices.
3. One product price history.
4. Daily average price.
5. Biggest price drops.
6. New products.
7. Cheapest five laptops.
8. Price summary by website.
9. Products with price increase above 15%.
10. Out-of-stock books.

The SQL practice script completed successfully and displayed the query results.

### 6.5 Database Validation

The `day1_check.py` script validates the database.

Validation results:

- Website count matches: 3.
- Products without history: 0.
- Books matched: 999 products.
- Laptops matched: 52 products.
- Tablets matched: 19 products.

**Day 1 checks passed!**

### 6.6 Interactive Charts

Four interactive Plotly charts were created to analyze product price movements.

| File | Description |
|---|---|
| charts.py | Contains reusable chart functions |
| try_charts.py | Loads data and generates four charts |
| chart1_trend.html | Product Price Trend with Moving Average |
| chart2_index.html | Price Index by Website |
| chart3_movers.html | Biggest Price Changes |
| chart4_activity.html | Daily Price Changes |

**Chart Details**

1. Product Price Trend: Displays product price movement over time with a moving average.
2. Price Index by Website: Compares price index changes across books, laptops and tablets.
3. Biggest Price Changes: Highlights products with the largest price drops and increases.
4. Daily Price Changes: Displays daily product price activity.

All four charts were generated successfully and saved as HTML files.

### 6.7 Insights and Analysis

The `insights.py` script analyzes price changes separately for each website.

**Analysis Period:** 2026-11-18 to 2026-12-10 (23 calendar days).

| Website | Products | Average Price | Price Drops ≥10% | Price Rises ≥10% | New Products |
|---|---:|---:|---:|---:|---:|
| Books | 999 | £35.07 | 90 | 41 | 49 |
| Laptops | 52 | £859.43 | 5 | 2 | 2 |
| Tablets | 19 | £229.73 | 1 | 0 | 0 |

**Key Findings**

- Books had the highest number of significant price changes.
- The biggest book price drop was 31.1%.
- The biggest laptop price drop was 27.6%.
- The biggest tablet price drop was 27.9%.
- A 10% threshold was used to identify significant price changes.

### 6.8 Automated HTML Report

The `make_report.py` script generates a consolidated report using the analysis results.

Generated files:

| File | Description |
|---|---|
| make_report.py | Generates the final HTML report |
| report.html | Consolidated HTML report |
| summary.txt | Written analysis summary |
| facts.json | Structured analysis facts |

The report was generated successfully and saved in the `HTML FILES` folder.

## 7. How to Run the Project

Open the project folder in Visual Studio Code and activate the Python virtual environment.

Open the terminal in the `PYTHON FILES` folder.

### Step 1 – Data Cleaning and Analysis

```powershell
py part1_clean.py
py part2_explore.py
py part3_changes.py
py make_test_snapshot.py
py part4_report.py
```

### Step 2 – Data Standardization and Database

```powershell
py standardise.py
py build_db.py
py sql_practice.py
py day1_check.py
```

### Step 3 – Charts and Reporting

```powershell
py try_charts.py
py insights.py
py make_report.py
```

After running the scripts, open the generated HTML files in a web browser to view the interactive charts and final report.

## 8. Final Project Outputs

The completed project includes:

- Scraped website datasets.
- Cleaned book dataset.
- Standardized product dataset.
- Simulated product price history.
- SQLite database.
- SQL query results.
- Database validation results.
- Four interactive Plotly charts for book analysis.
- Four interactive Plotly charts for price intelligence.
- Price analysis insights.
- Snapshot comparison reports.
- Consolidated HTML report.
- Written summary and JSON facts.
- Key takeaways.

## 9. Conclusion

This project demonstrates a complete data collection and price intelligence workflow using Python.

The work includes web scraping, data cleaning, data validation, exploratory data analysis, data standardization, SQLite database management, SQL queries, price history tracking, interactive visualization, change detection and automated report generation.

The project provided hands-on experience with Python, Pandas, NumPy, BeautifulSoup, Playwright, SQLite, SQL and Plotly.

It also helped develop practical skills in data processing, database operations, data analysis and reporting.
