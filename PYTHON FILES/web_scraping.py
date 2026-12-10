
import requests
import pandas as pd
import time
import os

from bs4 import BeautifulSoup
from urllib.parse import urljoin
from datetime import datetime
from pathlib import Path


# Website details
BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

TOTAL_PAGES = 50

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}


# CSV output folder
PROJECT_FOLDER = Path(__file__).resolve().parent.parent
OUTPUT_FOLDER = PROJECT_FOLDER / "CSV FILES"

OUTPUT_FOLDER.mkdir(exist_ok=True)


def scrape_page(page_number):

    url = BASE_URL.format(page_number)

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=10
        )

        response.raise_for_status()
        response.encoding = "utf-8"

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        books = soup.find_all(
            "article",
            class_="product_pod"
        )

        print(f"Page {page_number}: {len(books)} books")

        rows = []

        # Check 3 and Check 4: Inspect first book
        if page_number == 1 and books:

            first_book = books[0]

            print("\n--- FIRST BOOK HTML ---")
            print(first_book.prettify())

            print("\n--- FIRST BOOK FIELD TEST ---")

            print("Title:", first_book.h3.a["title"])

            print(
                "Price:",
                first_book.find(
                    "p",
                    class_="price_color"
                ).get_text(strip=True)
            )

            print(
                "Rating:",
                first_book.find(
                    "p",
                    class_="star-rating"
                )["class"]
            )

            print(
                "Availability:",
                first_book.find(
                    "p",
                    class_="instock"
                ).get_text(strip=True)
            )

        # Extract all books
        for book in books:

            try:

                title = book.h3.a["title"]

                price_text = book.find(
                    "p",
                    class_="price_color"
                ).get_text(strip=True)

                price = float(
                    price_text.replace("£", "")
                )

                rating_class = book.find(
                    "p",
                    class_="star-rating"
                )["class"]

                rating = RATING_MAP.get(
                    rating_class[1],
                    0
                )

                stock_text = book.find(
                    "p",
                    class_="instock"
                ).get_text(strip=True)

                in_stock = "In stock" in stock_text

                book_link = urljoin(
                    url,
                    book.h3.a["href"]
                )

                rows.append({
                    "title": title,
                    "price": price,
                    "rating": rating,
                    "in_stock": in_stock,
                    "book_link": book_link
                })

            except (AttributeError, KeyError, ValueError) as error:

                print("Book extraction error:", error)

        return rows

    except requests.exceptions.RequestException as error:

        print(f"Page {page_number} error:", error)

        return []


# Main scraping process
if __name__ == "__main__":

    all_books = []

    for page in range(1, TOTAL_PAGES + 1):

        page_books = scrape_page(page)

        all_books.extend(page_books)

        time.sleep(1)

    # Convert data into DataFrame
    df = pd.DataFrame(all_books)

    # Add scraping date and time
    now = datetime.now()

    df["scraped_at"] = now.strftime(
        "%Y-%m-%d %H:%M"
    )

    # Save CSV files inside CSV FILES folder
    snapshot_file = f"books_{now:%Y-%m-%d}.csv"

    latest_path = OUTPUT_FOLDER / "books.csv"
    snapshot_path = OUTPUT_FOLDER / snapshot_file

    df.to_csv(
        latest_path,
        index=False
    )

    df.to_csv(
        snapshot_path,
        index=False
    )

    print("\n--- FINAL RESULT ---")

    print(df.head())

    print("\nTotal books scraped:", len(df))

    print("\nCSV files saved:")
    print(latest_path)
    print(snapshot_path)
