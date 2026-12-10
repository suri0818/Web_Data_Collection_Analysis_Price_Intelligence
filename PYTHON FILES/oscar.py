
import requests
import pandas as pd
import time
from pathlib import Path

# STEP 1: Website URL

BASE_URL = "https://www.scrapethissite.com/pages/ajax-javascript/"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

# STEP 2: Output folder

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
OUTPUT_FOLDER = PROJECT_FOLDER / "CSV FILES"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# STEP 3: Select years

years = [2014, 2013, 2012]

all_films = []

# STEP 4: Fetch data

for year in years:

    params = {
        "ajax": "true",
        "year": year
    }

    try:
        response = requests.get(
            BASE_URL,
            params=params,
            headers=HEADERS,
            timeout=20
        )

        response.raise_for_status()

        films = response.json()

        print(f"Year: {year} | Status Code: {response.status_code}")
        print(f"Films found: {len(films)}")

        # STEP 5: Extract film details

        for film in films:

            all_films.append({
                "title": film.get("title"),
                "year": film.get("year"),
                "awards": film.get("awards")
            })

    except requests.exceptions.RequestException as e:
        print(f"Request failed for {year}: {e}")

    except ValueError:
        print(f"Invalid JSON response for year: {year}")

    time.sleep(1)

# STEP 6: Create DataFrame

df = pd.DataFrame(
    all_films,
    columns=["title", "year", "awards"]
)

# STEP 7: Remove duplicates

df = df.drop_duplicates()

# STEP 8: Save CSV

output_file = OUTPUT_FOLDER / "oscar_films.csv"
df.to_csv(output_file, index=False)

# STEP 9: Display results

print("\nFIRST 5 OSCAR FILMS:")
print(df.head())

print("\nTotal films:", len(df))
print(f"\nSaved data to {output_file}")
