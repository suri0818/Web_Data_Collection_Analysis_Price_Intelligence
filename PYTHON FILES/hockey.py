
# ==========================================
# LEVEL 3 - HOCKEY TEAMS WEB SCRAPER
# ==========================================

import requests
import pandas as pd
import time

from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin


# ==========================================
# STEP 1: WEBSITE DETAILS
# ==========================================

START_URL = "https://www.scrapethissite.com/pages/forms/"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
OUTPUT_FOLDER = PROJECT_FOLDER / "CSV FILES"

OUTPUT_FOLDER.mkdir(exist_ok=True)


# ==========================================
# STEP 2: EXTRACT TEAM DETAILS
# ==========================================

def extract_team(card):

    name = card.select_one("td.name")
    year = card.select_one("td.year")
    wins = card.select_one("td.wins")
    losses = card.select_one("td.losses")

    if not all([name, year, wins, losses]):
        return None

    return {
        "team": name.get_text(strip=True),
        "year": int(year.get_text(strip=True)),
        "wins": int(wins.get_text(strip=True)),
        "losses": int(losses.get_text(strip=True))
    }


# ==========================================
# STEP 3: GET WEBPAGE WITH RETRIES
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

            print("Request error:", error)

            if attempt < 3:
                print("Retrying after 3 seconds...")
                time.sleep(3)

            else:
                print("Unable to load webpage.")
                return None


# ==========================================
# STEP 4: SCRAPE ALL PAGES
# ==========================================

all_teams = []

url = START_URL
page_number = 1

while url:

    print(f"\n========== PAGE {page_number} ==========")

    soup = get_soup(url)

    if soup is None:
        break

    cards = soup.select("tr.team")

    print(f"Teams found: {len(cards)}")

    for card in cards:

        try:
            team = extract_team(card)

            if team is not None:
                all_teams.append(team)

        except (AttributeError, ValueError) as error:
            print("Skipped one team:", error)

    # Find next page link

    next_link = None

    for link in soup.select("ul.pagination a"):

        if link.get_text(strip=True) in ["Next", "»"]:
            next_link = link
            break

    if next_link and next_link.get("href"):

        next_url = urljoin(url, next_link["href"])

        if next_url == url:
            print("Same page detected. Stopping pagination.")
            break

        url = next_url

    else:
        url = None

    page_number += 1

    if url:
        time.sleep(1)


# ==========================================
# STEP 5: CREATE DATAFRAME
# ==========================================

df = pd.DataFrame(
    all_teams,
    columns=["team", "year", "wins", "losses"]
)


# ==========================================
# STEP 6: REMOVE DUPLICATES
# ==========================================

rows_before = len(df)

df = df.drop_duplicates().reset_index(drop=True)

rows_after = len(df)

print("\nDuplicate rows removed:", rows_before - rows_after)


# ==========================================
# STEP 7: SAVE CSV FILE
# ==========================================

if not df.empty:

    output_file = OUTPUT_FOLDER / "hockey_teams.csv"

    df.to_csv(
        output_file,
        index=False
    )

    print("\nCSV saved successfully:")
    print(output_file)

else:
    print("\nNo hockey team data collected.")


# ==========================================
# STEP 8: DISPLAY RESULTS
# ==========================================

print("\n========== FIRST 5 HOCKEY TEAMS ==========")
print(df.head())

print("\nTotal records:", len(df))


# ==========================================
# FINAL STATUS
# ==========================================

print("\n==========================================")
print("HOCKEY SCRAPING COMPLETED!")
print("==========================================")
