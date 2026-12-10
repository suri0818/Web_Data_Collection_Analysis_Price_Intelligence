
from playwright.sync_api import sync_playwright
import pandas as pd
from pathlib import Path
from datetime import datetime

# CSV output folder

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
OUTPUT_FOLDER = PROJECT_FOLDER / "CSV FILES"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

all_quotes = []

# Dynamic web scraping

with sync_playwright() as p:

    browser = p.chromium.launch(headless=True)

    try:
        page = browser.new_page()

        page.goto(
            "https://quotes.toscrape.com/js/",
            wait_until="domcontentloaded",
            timeout=30000
        )

        page.wait_for_selector(".quote", timeout=15000)

        quotes = page.query_selector_all(".quote")

        print("Quotes found:", len(quotes))

        for q in quotes:

            text_tag = q.query_selector(".text")
            author_tag = q.query_selector(".author")

            if not text_tag or not author_tag:
                continue

            text = text_tag.inner_text()
            author = author_tag.inner_text()

            print(text, "-", author)

            all_quotes.append({
                "text": text,
                "author": author
            })

    finally:
        browser.close()


# Create DataFrame

df = pd.DataFrame(
    all_quotes,
    columns=["text", "author"]
)

# Add scraping date and time

now = datetime.now()
df["scraped_at"] = now.strftime("%Y-%m-%d %H:%M")

# Save CSV

output_file = OUTPUT_FOLDER / "dynamic_quotes.csv"
df.to_csv(output_file, index=False)

# Final output

print("\n--- FINAL RESULT ---")
print(df.head())

print("\nTotal dynamic quotes:", len(df))
print("\nSaved CSV file:", output_file)
