
# ==========================================
# LEVEL 2 - E-COMMERCE LAPTOP SCRAPER
# ==========================================

import requests
import pandas as pd
import time

from bs4 import BeautifulSoup
from urllib.parse import urljoin
from pathlib import Path


# ==========================================
# STEP 1: WEBSITE SETTINGS
# ==========================================

START_URL = "https://webscraper.io/test-sites/e-commerce/static/computers/laptops"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
OUTPUT_FOLDER = PROJECT_FOLDER / "CSV FILES"

OUTPUT_FOLDER.mkdir(exist_ok=True)


# ==========================================
# STEP 2: EXTRACT LAPTOP DETAILS
# ==========================================

def extract_laptop(card):

    name_tag = card.select_one("a.title")
    price_tag = card.select_one("h4.price")
    description_tag = card.select_one("p.description")

    if not all([name_tag, price_tag, description_tag]):
        return None

    name = name_tag.get_text(strip=True)

    price_text = price_tag.get_text(strip=True)
    price = float(price_text.replace("$", "").replace(",", ""))

    description = description_tag.get_text(strip=True)

    return {
        "name": name,
        "price": price,
        "description": description
    }


# ==========================================
# STEP 3: GET WEBSITE PAGE WITH RETRIES
# ==========================================

def get_soup(url):

    for attempt in range(1, 4):

        try:
            print(f"Connecting... Attempt {attempt}/3")

            response = requests.get(
                url,
                headers=HEADERS,
                timeout=(10, 30)
            )

            response.raise_for_status()
            response.encoding = "utf-8"

            return BeautifulSoup(
                response.text,
                "html.parser"
            )

        except requests.exceptions.RequestException as error:

            print("Connection error:", error)

            if attempt < 3:
                print("Retrying after 3 seconds...")
                time.sleep(3)

            else:
                print("Unable to load webpage.")
                return None


# ==========================================
# STEP 4: SCRAPE ALL LAPTOP PAGES
# ==========================================

all_laptops = []

url = START_URL
page_number = 1
visited_urls = set()

while url:

    if url in visited_urls:
        print("Repeated page detected. Stopping.")
        break

    visited_urls.add(url)

    print(f"\n========== PAGE {page_number} ==========")

    soup = get_soup(url)

    if soup is None:
        break

    cards = soup.select("div.thumbnail")

    print(f"Page {page_number}: {len(cards)} laptops")

    for card in cards:

        try:
            laptop = extract_laptop(card)

            if laptop is not None:
                all_laptops.append(laptop)

        except (AttributeError, ValueError) as error:
            print("Skipped one laptop:", error)

    # Find next page link

    next_url = None

    for link in soup.select("ul.pagination a"):

        if link.get_text(strip=True) in ["›", "Next", "»"]:

            href = link.get("href")

            if href:
                next_url = urljoin(url, href)

            break

    url = next_url
    page_number += 1

    if url:
        time.sleep(1)


# ==========================================
# STEP 5: CREATE DATAFRAME
# ==========================================

df = pd.DataFrame(
    all_laptops,
    columns=["name", "price", "description"]
)


# ==========================================
# STEP 6: REMOVE DUPLICATES
# ==========================================

rows_before = len(df)

df = df.drop_duplicates().reset_index(drop=True)

print("\nDuplicate rows removed:", rows_before - len(df))


# ==========================================
# STEP 7: SAVE CSV FILE
# ==========================================

if not df.empty:

    output_file = OUTPUT_FOLDER / "laptops.csv"

    df.to_csv(
        output_file,
        index=False
    )

    print("\nCSV saved successfully:")
    print(output_file)

else:
    print("\nNo laptop data collected.")


# ==========================================
# STEP 8: DISPLAY RESULTS
# ==========================================

print("\n========== FIRST 5 LAPTOPS ==========")
print(df.head())

print("\nTotal laptops:", len(df))


# ==========================================
# FINAL STATUS
# ==========================================

print("\n==========================================")
print("LAPTOP SCRAPING COMPLETED!")
print("==========================================")
