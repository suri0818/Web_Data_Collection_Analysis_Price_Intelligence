
import json
from datetime import date
from pathlib import Path

from charts import (
    load_history,
    movers,
    trend_chart,
    index_chart,
    movers_chart,
    activity_chart
)

from insights import compute_facts, facts_to_text


# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "HTML FILES"
OUTPUT_DIR.mkdir(exist_ok=True)


# Report styling
STYLE = """
body {
    font-family: Arial, sans-serif;
    max-width: 1000px;
    margin: 30px auto;
    padding: 0 16px;
    color: #333333;
}
h1 {
    color: #17324D;
}
pre {
    background: #F3F4F6;
    padding: 12px;
    white-space: pre-wrap;
    line-height: 1.5;
}
"""


# Load data and calculate facts
history = load_history()

facts = compute_facts(history)

summary = facts_to_text(facts)


# Find product with biggest price drop
top = movers(history).nsmallest(
    1, "change_pct"
).iloc[0]


# Create four charts
figures = [
    trend_chart(history, top["source"], top["product"]),
    index_chart(history),
    movers_chart(history),
    activity_chart(history)
]


# Convert charts into HTML
charts_html = "".join(
    fig.to_html(
        full_html=False,
        include_plotlyjs="cdn" if i == 0 else False
    )
    for i, fig in enumerate(figures)
)


# Build complete report page
page = (
    "<!doctype html><html><head>"
    "<meta charset='utf-8'>"
    "<title>Price Intelligence Report</title>"
    f"<style>{STYLE}</style>"
    "</head><body>"
    "<h1>E-Commerce Price Intelligence Report</h1>"
    f"<p>Generated on {date.today()}</p>"
    "<h2>Summary</h2>"
    f"<pre>{summary}</pre>"
    "<h2>Charts</h2>"
    f"{charts_html}"
    "</body></html>"
)


# Save report files
report_file = OUTPUT_DIR / "report.html"
summary_file = OUTPUT_DIR / "summary.txt"
facts_file = OUTPUT_DIR / "facts.json"


with open(report_file, "w", encoding="utf-8") as file:
    file.write(page)


with open(summary_file, "w", encoding="utf-8") as file:
    file.write(summary)


with open(facts_file, "w", encoding="utf-8") as file:
    json.dump(facts, file, indent=2)


print("Report created successfully!")
print("Saved report.html")
print("Saved summary.txt")
print("Saved facts.json")
print("Output folder:", OUTPUT_DIR)
