
import requests
import pandas as pd
import time
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# STEP 1: Website settings

START_URL = "https://webscraper.io/test-sites/e-commerce/static/computers/tablets"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

# STEP 2: CSV output folder

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
OUTPUT_FOLDER = PROJECT_FOLDER / "CSV FILES"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# STEP 3: Extract tablet details

def extract_tablet(card):

    name_tag = card.select_one("a.title")
    price_tag = card.select_one("h4.price")
    description_tag = card.select_one("p.description")

    if not name_tag or not price_tag or not description_tag:
        raise ValueError("Required product details are missing")

    name = name_tag.get_text(strip=True)

    price_text = price_tag.get_text(strip=True)
    price = float(price_text.replace("$", "").replace(",", ""))

    description = description_tag.get_text(strip=True)

    return {
        "name": name,
        "price": price,
        "description": description
    }


# STEP 4: Get website page

def get_soup(url):

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=20
        )

        response.raise_for_status()

        return BeautifulSoup(response.text, "html.parser")

    except requests.exceptions.RequestException as error:
        print("Website connection error:", error)
        return None


# STEP 5: Scrape all tablet pages

all_tablets = []

url = START_URL
page_number = 1
visited_urls = set()

while url and url not in visited_urls:

    visited_urls.add(url)

    soup = get_soup(url)

    if soup is None:
        break

    cards = soup.select("div.thumbnail")

    print(f"Page {page_number}: {len(cards)} tablets")

    for card in cards:

        try:
            tablet = extract_tablet(card)
            all_tablets.append(tablet)

        except (AttributeError, ValueError) as error:
            print("Skipped one tablet:", error)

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


# STEP 6: Create DataFrame

df = pd.DataFrame(
    all_tablets,
    columns=["name", "price", "description"]
)

df = df.drop_duplicates()


# STEP 7: Save CSV

output_file = OUTPUT_FOLDER / "tablets.csv"
df.to_csv(output_file, index=False)


# STEP 8: Display results

print("\nFIRST 5 TABLETS:")
print(df.head())

print("\nTotal tablets:", len(df))

print(f"\nSaved tablet data to {output_file}")
