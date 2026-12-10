
# ==========================================
# LEVEL 5 - BOOKS WEB SCRAPING
# ==========================================

import requests
import pandas as pd
import time
import re

from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin


# ==========================================
# STEP 1: WEBSITE SETTINGS
# ==========================================

START_URL = "https://books.toscrape.com/catalogue/page-1.html"

MAX_PAGES = 2

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
OUTPUT_FOLDER = PROJECT_FOLDER / "CSV FILES"

OUTPUT_FOLDER.mkdir(exist_ok=True)


# ==========================================
# STEP 2: RATING CONVERSION
# ==========================================

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}


# ==========================================
# STEP 3: WEBSITE REQUEST WITH RETRIES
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

            print("Status Code:", response.status_code)

            return BeautifulSoup(
                response.text,
                "html.parser"
            )

        except requests.exceptions.RequestException as error:

            print("Request Error:", error)

            if attempt < 3:
                print("Retrying after 3 seconds...")
                time.sleep(3)

            else:
                print("Unable to connect to website.")
                return None


# ==========================================
# STEP 4: EXTRACT BOOK DETAILS
# ==========================================

def extract_book(book, page_url):

    title_tag = book.select_one("h3 a")
    price_tag = book.select_one(".price_color")
    rating_tag = book.select_one(".star-rating")
    availability_tag = book.select_one(".availability")

    if not all([
        title_tag,
        price_tag,
        rating_tag,
        availability_tag
    ]):
        return None

    title = title_tag.get("title")

    book_link = urljoin(
        page_url,
        title_tag.get("href", "")
    )

    # Extract price
    price_text = price_tag.get_text(strip=True)

    price_match = re.search(
        r"\d+(?:\.\d+)?",
        price_text
    )

    if not price_match:
        return None

    price = float(price_match.group())

    # Extract rating
    rating_classes = rating_tag.get("class", [])

    rating_word = next(
        (word for word in rating_classes if word in RATING_MAP),
        None
    )

    rating = RATING_MAP.get(rating_word)

    # Extract availability
    availability = availability_tag.get_text(strip=True)

    return {
        "Title": title,
        "Price": price,
        "Rating": rating,
        "Availability": availability,
        "Book_Link": book_link
    }


# ==========================================
# STEP 5: SCRAPE FIRST TWO PAGES
# ==========================================

books = []

url = START_URL

for page in range(1, MAX_PAGES + 1):

    print(f"\n========== PAGE {page} ==========")

    soup = get_soup(url)

    if soup is None:
        break

    book_items = soup.select("article.product_pod")

    print("Total Books on Page:", len(book_items))

    for book in book_items:

        try:
            book_data = extract_book(book, url)

            if book_data is not None:
                books.append(book_data)

        except (AttributeError, TypeError, ValueError) as error:
            print("Book Extraction Error:", error)

    # Find next page
    next_button = soup.select_one("li.next a")

    if page < MAX_PAGES and next_button:

        url = urljoin(
            url,
            next_button.get("href", "")
        )

    else:
        break

    time.sleep(1)


# ==========================================
# STEP 6: CREATE DATAFRAME
# ==========================================

df = pd.DataFrame(
    books,
    columns=[
        "Title",
        "Price",
        "Rating",
        "Availability",
        "Book_Link"
    ]
)


# ==========================================
# STEP 7: REMOVE DUPLICATES
# ==========================================

df = df.drop_duplicates(
    subset="Title"
).reset_index(drop=True)


# ==========================================
# STEP 8: SAVE CSV
# ==========================================

if not df.empty:

    output_file = OUTPUT_FOLDER / "level5_books.csv"

    df.to_csv(
        output_file,
        index=False
    )

    print("\nScraping Completed!")
    print("Total Books Collected:", len(df))
    print("CSV file saved:", output_file)

    print("\nFIRST 5 RECORDS:")
    print(df.head())

else:
    print("\nNo books collected.")


# ==========================================
# FINAL STATUS
# ==========================================

print("\n==========================================")
print("LEVEL 5 SCRAPING COMPLETED!")
print("==========================================")
