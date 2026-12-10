
import pandas as pd
from pathlib import Path


# ==========================================
# FILE PATHS
# ==========================================

SCRIPT_FOLDER = Path(__file__).resolve().parent
PROJECT_FOLDER = SCRIPT_FOLDER.parent

CSV_FOLDER = PROJECT_FOLDER / "CSV FILES"

INPUT_FILE = CSV_FOLDER / "books.csv"
OUTPUT_FILE = CSV_FOLDER / "books_clean.csv"


# ==========================================
# STEP 1.1: LOAD DATA
# ==========================================

print("\n========== STEP 1.1: LOAD DATA ==========")

df = pd.read_csv(INPUT_FILE)

print("\nDATA SHAPE:")
print(df.shape)

print("\nFIRST 5 ROWS:")
print(df.head())


# ==========================================
# STEP 1.2: CHECK DATA TYPES
# ==========================================

print("\n========== STEP 1.2: CHECK DATA TYPES ==========")

df.info()

print("\nDATA TYPES:")
print(df.dtypes)


# ==========================================
# STEP 1.3: CHECK MISSING VALUES
# ==========================================

print("\n========== STEP 1.3: MISSING VALUES ==========")

print(df.isnull().sum())


# ==========================================
# STEP 1.4: FIND DUPLICATES
# ==========================================

print("\n========== STEP 1.4: DUPLICATES ==========")

print("Fully duplicated rows:", df.duplicated().sum())
print("Repeated titles:", df["title"].duplicated().sum())


# ==========================================
# STEP 1.5: CHECK ODD VALUES
# ==========================================

print("\n========== STEP 1.5: ODD VALUES ==========")

print(df.describe())

print("Prices <= 0:", (df["price"] <= 0).sum())

print("\nRATING COUNTS:")
print(df["rating"].value_counts().sort_index())

print("\nSTOCK COUNTS:")
print(df["in_stock"].value_counts())

print(
    "\nTitles with extra spaces:",
    (df["title"] != df["title"].str.strip()).sum()
)


# ==========================================
# STEP 1.6: CLEAN DATA
# ==========================================

print("\n========== STEP 1.6: CLEAN DATA ==========")


def clean_data(df):

    df = df.copy()

    df["title"] = df["title"].str.strip()

    df = df.dropna(subset=["title", "price"])

    df = df.drop_duplicates(subset="title")

    df = df[df["price"] > 0]

    df["price"] = pd.to_numeric(df["price"])

    df["rating"] = pd.to_numeric(df["rating"])

    df["in_stock"] = (
        df["in_stock"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map({"true": True, "false": False})
    )

    return df.reset_index(drop=True)


clean = clean_data(df)

print("Rows before cleaning:", len(df))
print("Rows after cleaning:", len(clean))


# ==========================================
# SAVE CLEANED DATA
# ==========================================

clean.to_csv(OUTPUT_FILE, index=False)

print("\nCleaned file saved:")
print(OUTPUT_FILE)


# ==========================================
# STEP 1.7: DATA QUALITY CHECKS
# ==========================================

print("\n========== STEP 1.7: DATA QUALITY CHECKS ==========")

assert clean["title"].is_unique, "Duplicate titles found"

assert clean["price"].gt(0).all(), "Invalid prices found"

assert clean["rating"].between(1, 5).all(), "Invalid ratings found"

assert clean["in_stock"].notna().all(), "Invalid stock values found"

assert clean.isnull().sum().sum() == 0, "Missing values found"

print("All checks passed")


# ==========================================
# COMPLETED
# ==========================================

print("\n==========================================")
print("PART 1 COMPLETED SUCCESSFULLY!")
print("==========================================")
