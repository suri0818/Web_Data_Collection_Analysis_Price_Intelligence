
import glob
import os
from pathlib import Path

import pandas as pd

from analysis_tools import clean_data, compare


# ==========================================
# PART 4: AUTOMATED REPORT GENERATION
# ==========================================

# Folder paths
SCRIPT_FOLDER = Path(__file__).resolve().parent
SUBMISSION_FOLDER = SCRIPT_FOLDER.parent

CSV_FOLDER = SUBMISSION_FOLDER / "CSV FILES"


# ==========================================
# STEP 4.3 - WRITE REPORT
# ==========================================

def write_report(result, old_file, new_file):

    """Save result tables and summary in a report folder."""

    folder_name = (
        "report_"
        + Path(new_file).stem.replace("books_", "")
    )

    report_folder = SUBMISSION_FOLDER / folder_name

    os.makedirs(report_folder, exist_ok=True)

    # Save four result CSV files
    for name, table in result.items():

        table.to_csv(
            report_folder / f"{name}.csv",
            index=False
        )

    # Create summary
    summary = (
        f"Changes between {Path(old_file).name} "
        f"and {Path(new_file).name}: "
        f"{len(result['drops'])} price drops, "
        f"{len(result['increases'])} price increases, "
        f"{len(result['new'])} new products, "
        f"{len(result['removed'])} removed products."
    )

    # Save summary text file
    with open(
        report_folder / "summary.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(summary)

    return report_folder, summary


# ==========================================
# STEP 4.3 - FIND SNAPSHOTS
# ==========================================

files = sorted(
    glob.glob(
        str(CSV_FOLDER / "books_20*.csv")
    )
)

print("\nSNAPSHOTS FOUND:")

for file in files:
    print(Path(file).name)


if len(files) < 2:

    raise ValueError(
        "At least two dated snapshots are required."
    )


# Select the two most recent snapshots
old_file = files[-2]
new_file = files[-1]

print("\nOLD SNAPSHOT:", Path(old_file).name)
print("NEW SNAPSHOT:", Path(new_file).name)


# ==========================================
# STEP 4.3 - LOAD AND CLEAN DATA
# ==========================================

old = clean_data(
    pd.read_csv(old_file)
)

new = clean_data(
    pd.read_csv(new_file)
)


# ==========================================
# STEP 4.3 - COMPARE SNAPSHOTS
# ==========================================

result = compare(
    old,
    new,
    threshold=10
)


# ==========================================
# STEP 4.3 - GENERATE REPORT
# ==========================================

folder, summary = write_report(
    result,
    old_file,
    new_file
)

print("\nREPORT SUMMARY:")
print(summary)

print("\nSAVED IN FOLDER:")
print(folder)


# ==========================================
# PART 4 COMPLETED
# ==========================================

print("\n========================================")
print("PART 4 COMPLETED SUCCESSFULLY!")
print("========================================")


