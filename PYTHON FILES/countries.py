
# ==========================================
# LEVEL 3 - COUNTRIES WEB SCRAPING
# ==========================================

import requests
import pandas as pd
import time

from pathlib import Path
from bs4 import BeautifulSoup


# ==========================================
# STEP 1: WEBSITE DETAILS
# ==========================================

URL = "https://www.scrapethissite.com/pages/simple/"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
OUTPUT_FOLDER = PROJECT_FOLDER / "CSV FILES"

OUTPUT_FOLDER.mkdir(exist_ok=True)


# ==========================================
# STEP 2: CONNECT TO WEBSITE WITH RETRIES
# ==========================================

def get_website_data():

    for attempt in range(1, 4):

        try:
            print(f"Connecting to website... Attempt {attempt}/3")

            response = requests.get(
                URL,
                headers=HEADERS,
                timeout=(10, 30)
            )

            response.raise_for_status()

            response.encoding = "utf-8"

            print("Website connected successfully!")
            print("Status Code:", response.status_code)

            return response.text

        except requests.exceptions.RequestException as error:

            print("Connection error:", error)

            if attempt < 3:
                print("Retrying after 3 seconds...\n")
                time.sleep(3)

            else:
                print("Website connection failed after 3 attempts.")
                return None


# ==========================================
# STEP 3: PARSE HTML
# ==========================================

html = get_website_data()

if html is None:
    raise SystemExit("Scraping stopped. Please try again later.")

soup = BeautifulSoup(
    html,
    "html.parser"
)


# ==========================================
# STEP 4: FIND COUNTRY CARDS
# ==========================================

countries = soup.select("div.country")

print("\nTotal countries found:", len(countries))

if not countries:
    raise SystemExit("No country data found. Please check the website.")


# ==========================================
# STEP 5: EXTRACT COUNTRY DETAILS
# ==========================================

all_countries = []

for country in countries:

    try:
        name_tag = country.select_one("h3.country-name")
        capital_tag = country.select_one("span.country-capital")
        population_tag = country.select_one("span.country-population")
        area_tag = country.select_one("span.country-area")

        if not all([name_tag, capital_tag, population_tag, area_tag]):
            continue

        name = name_tag.get_text(strip=True)
        capital = capital_tag.get_text(strip=True)
        population = int(population_tag.get_text(strip=True))
        area = float(area_tag.get_text(strip=True))

        all_countries.append({
            "country": name,
            "capital": capital,
            "population": population,
            "area": area
        })

    except (ValueError, AttributeError) as error:
        print("Country extraction error:", error)


# ==========================================
# STEP 6: CREATE DATAFRAME
# ==========================================

df = pd.DataFrame(all_countries)


# ==========================================
# STEP 7: SAVE CSV FILE
# ==========================================

if not df.empty:

    output_file = OUTPUT_FOLDER / "countries.csv"

    df.to_csv(
        output_file,
        index=False
    )

    print("\nFIRST 5 COUNTRIES:")
    print(df.head())

    print("\nTotal countries:", len(df))

    print("\nCSV saved successfully:")
    print(output_file)

else:
    print("No country records were extracted.")


# ==========================================
# FINAL STATUS
# ==========================================

print("\n==========================================")
print("COUNTRIES SCRAPING COMPLETED!")
print("==========================================")
