
from pathlib import Path

from charts import (
    load_history,
    movers,
    trend_chart,
    index_chart,
    movers_chart,
    activity_chart
)


# Load history from database
history = load_history()

print("History shape:", history.shape)

print("\nData types:")
print(history.dtypes)

print("\nFirst 3 rows:")
print(history.head(3))


# Calculate price changes
m = movers(history)

print("\nBiggest price drops:")
print(m.nsmallest(3, "change_pct"))


# Create output folder
base_dir = Path(__file__).resolve().parent.parent
output_dir = base_dir / "HTML FILES"
output_dir.mkdir(exist_ok=True)


# Chart 1: Product Price Trend
top = m.nsmallest(1, "change_pct").iloc[0]

fig1 = trend_chart(
    history,
    top["source"],
    top["product"]
)

file1 = output_dir / "chart1_trend.html"
fig1.write_html(str(file1))

print("\nChart 1 created successfully!")
print("Product:", top["product"])
print("Website:", top["source"])
print("Price change:", top["change_pct"], "%")
print("Saved at:", file1)


# Chart 2: Price Index by Website
fig2 = index_chart(history)

file2 = output_dir / "chart2_index.html"
fig2.write_html(str(file2))

print("\nChart 2 created successfully!")
print("Saved at:", file2)


# Chart 3: Biggest Price Changes
fig3 = movers_chart(history)

file3 = output_dir / "chart3_movers.html"
fig3.write_html(str(file3))

print("\nChart 3 created successfully!")
print("Saved at:", file3)


# Chart 4: Daily Price Changes
fig4 = activity_chart(history)

file4 = output_dir / "chart4_activity.html"
fig4.write_html(str(file4))

print("\nChart 4 created successfully!")
print("Saved at:", file4)


# Display all charts
fig1.show()
fig2.show()
fig3.show()
fig4.show()


print("\nAll 4 charts created successfully!")
