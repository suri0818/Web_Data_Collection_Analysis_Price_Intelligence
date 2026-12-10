
import pandas as pd
import plotly.express as px
import plotly.io as pio

from db_tools import q

pio.templates.default = "plotly_white"


# Load price history from database
HISTORY_SQL = """
    SELECT
        s.name AS source,
        p.name AS product,
        p.rating,
        h.price,
        h.in_stock,
        h.scraped_date
    FROM price_history h
    JOIN products p
        ON p.product_id = h.product_id
    JOIN sources s
        ON s.source_id = p.source_id
"""


def load_history():
    """Load all product prices from the database."""

    df = q(HISTORY_SQL)

    df["scraped_date"] = pd.to_datetime(df["scraped_date"])

    return df.sort_values(
        ["source", "product", "scraped_date"]
    ).reset_index(drop=True)


def movers(history):
    """Calculate percentage change for each product."""

    h = history.sort_values(
        ["source", "product", "scraped_date"]
    )

    first = h.groupby(
        ["source", "product"]
    ).first().reset_index()

    last = h.groupby(
        ["source", "product"]
    ).last().reset_index()

    m = first[
        ["source", "product", "price"]
    ].merge(
        last[["source", "product", "price"]],
        on=["source", "product"],
        suffixes=("_start", "_end")
    )

    m["change_pct"] = (
        (m["price_end"] - m["price_start"])
        / m["price_start"] * 100
    ).round(1)

    return m


# Chart 1: Product price trend with moving average
def trend_chart(history, source, product, window=3):
    """Show one product's price trend."""

    one = history[
        (history["source"] == source) &
        (history["product"] == product)
    ].copy()

    one = one.sort_values("scraped_date")

    one["moving_avg"] = (
        one["price"].rolling(window).mean()
    )

    change = (
        (one["price"].iloc[-1] - one["price"].iloc[0])
        / one["price"].iloc[0] * 100
    )

    title = (
        f"{product} ({source}): "
        f"{change:+.1f}% price change"
    )

    fig = px.line(
        one,
        x="scraped_date",
        y=["price", "moving_avg"],
        markers=True,
        title=title,
        labels={
            "scraped_date": "Date",
            "value": "Price",
            "variable": " "
        }
    )

    return fig


# Chart 2: Price index by website
def index_chart(history):
    """Compare website prices using an index."""

    h = history.sort_values(
        ["source", "product", "scraped_date"]
    ).copy()

    first_price = h.groupby(
        ["source", "product"]
    )["price"].transform("first")

    h["price_index"] = (
        h["price"] / first_price * 100
    )

    daily = (
        h.groupby(["scraped_date", "source"])["price_index"]
        .mean()
        .round(2)
        .reset_index()
    )

    fig = px.line(
        daily,
        x="scraped_date",
        y="price_index",
        color="source",
        markers=True,
        title="Price Index by Website (First Day = 100)",
        labels={
            "scraped_date": "Date",
            "price_index": "Price Index",
            "source": "Website"
        }
    )

    fig.add_hline(
        y=100,
        line_dash="dot",
        line_color="grey"
    )

    return fig


# Chart 3: Biggest price changes
def movers_chart(history, top=8):
    """Show biggest price drops and rises."""

    m = movers(history)

    big = pd.concat([
        m.nsmallest(top, "change_pct"),
        m.nlargest(top, "change_pct")
    ])

    big = big.drop_duplicates(
        ["source", "product"]
    ).sort_values("change_pct")

    big["direction"] = big["change_pct"].apply(
        lambda v: "Price drop" if v < 0 else "Price rise"
    )

    big["label"] = (
        big["product"].str.slice(0, 38)
        + " ("
        + big["source"]
        + ")"
    )

    fig = px.bar(
        big,
        x="change_pct",
        y="label",
        orientation="h",
        color="direction",
        color_discrete_map={
            "Price drop": "#2F855A",
            "Price rise": "#C53030"
        },
        title="Biggest Price Changes",
        labels={
            "change_pct": "Change (%)",
            "label": ""
        }
    )

    fig.update_layout(
        legend_title_text="",
        height=600
    )

    return fig


# Chart 4: Daily price changes
def activity_chart(history):
    """Count products whose prices changed each day."""

    h = history.sort_values(
        ["source", "product", "scraped_date"]
    ).copy()

    h["previous"] = h.groupby(
        ["source", "product"]
    )["price"].shift()

    h["changed"] = (
        h["previous"].notna() &
        (h["price"] != h["previous"])
    )

    daily = (
        h.groupby(["scraped_date", "source"])["changed"]
        .sum()
        .reset_index(name="products_changed")
    )

    fig = px.bar(
        daily,
        x="scraped_date",
        y="products_changed",
        color="source",
        barmode="group",
        title="Products Whose Price Changed Per Day",
        labels={
            "scraped_date": "Date",
            "products_changed": "Products Changed",
            "source": "Website"
        }
    )

    return fig
