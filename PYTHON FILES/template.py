
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin

import requests
import pandas as pd
from bs4 import BeautifulSoup


# ---------- 1. SETTINGS ----------

START_URL = "https://quotes.toscrape.com/"
ITEM_SELECTOR = "div.quote"
NEXT_SELECTOR = "li.next a"
OUTPUT_PREFIX = "quotes"
MAX_PAGES = 10

HEADERS = {
    "User-Agent": "Mozilla/5.0 (training project)"
}

# CSV output folder

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
OUTPUT_FOLDER = PROJECT_FOLDER / "CSV FILES"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# ---------- 2. EXTRACT ONE ITEM ----------

def extract_item(card):

    text_tag = card.select_one("span.text")
    author_tag = card.select_one("small.author")

    if not text_tag or not author_tag:
        raise ValueError("Quote details are missing")

    text = text_tag.get_text(strip=True)
    author = author_tag.get_text(strip=True)

    tags = [
        tag.get_text(strip=True)
        for tag in card.select("a.tag")
    ]

    return {
        "text": text.strip("\u201c\u201d"),
        "author": author,
        "tags": ", ".join(tags)
    }


# ---------- 3. GET WEBSITE PAGE ----------

def get_soup(url):

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=20
        )

        response.raise_for_status()

        return BeautifulSoup(
            response.text,
            "html.parser"
        )

    except requests.exceptions.RequestException as error:
        print(f"Website connection error: {error}")
        return None


# ---------- 4. SCRAPE ALL PAGES ----------

rows = []

url = START_URL
page_number = 1
visited_urls = set()

while url and page_number <= MAX_PAGES:

    if url in visited_urls:
        print("Repeated page detected. Stopping.")
        break

    visited_urls.add(url)

    soup = get_soup(url)

    if soup is None:
        break

    cards = soup.select(ITEM_SELECTOR)

    print(f"Page {page_number}: found {len(cards)} items")

    for card in cards:

        try:
            rows.append(extract_item(card))

        except (AttributeError, ValueError) as error:
            print("Skipped one item:", error)

    next_link = soup.select_one(NEXT_SELECTOR)

    href = next_link.get("href") if next_link else None

    url = urljoin(url, href) if href else None

    page_number += 1

    if url:
        time.sleep(1)


# ---------- 5. CREATE DATAFRAME ----------

df = pd.DataFrame(
    rows,
    columns=["text", "author", "tags"]
).drop_duplicates()


# ---------- 6. RECORD DATE AND TIME ----------

now = datetime.now()

df["scraped_at"] = now.strftime("%Y-%m-%d %H:%M")


# ---------- 7. SAVE CSV FILES ----------

latest_path = OUTPUT_FOLDER / f"{OUTPUT_PREFIX}.csv"

snapshot_path = OUTPUT_FOLDER / (
    f"{OUTPUT_PREFIX}_{now:%Y-%m-%d}.csv"
)

df.to_csv(latest_path, index=False)
df.to_csv(snapshot_path, index=False)


# ---------- 8. FINAL OUTPUT ----------

print("\n--- FINAL RESULT ---")

print(df.head())

print("\nTotal quotes scraped:", len(df))

print("\nCSV files saved:")
print(latest_path)
print(snapshot_path)
