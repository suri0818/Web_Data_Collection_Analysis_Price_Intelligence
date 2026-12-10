
import json

from charts import load_history, movers


def compute_facts(history, threshold=10):
    """Calculate key numbers for each website."""

    start = history["scraped_date"].min()
    end = history["scraped_date"].max()

    m = movers(history)

    facts = {
        "period_start": start.strftime("%Y-%m-%d"),
        "period_end": end.strftime("%Y-%m-%d"),
        "days": int((end - start).days) + 1,
        "threshold": threshold,
        "sources": {}
    }

    for source, group in history.groupby("source"):

        source_start = group["scraped_date"].min()
        source_end = group["scraped_date"].max()

        first_day = group[
            group["scraped_date"] == source_start
        ]

        last_day = group[
            group["scraped_date"] == source_end
        ]

        names_start = set(first_day["product"])
        names_today = set(last_day["product"])

        mine = m[m["source"] == source]

        worst = mine.nsmallest(1, "change_pct")

        facts["sources"][source] = {
            "period_start": source_start.strftime("%Y-%m-%d"),
            "period_end": source_end.strftime("%Y-%m-%d"),
            "products": int(len(last_day)),
            "average_price": round(
                float(last_day["price"].mean()), 2
            ),
            "price_drops": int(
                (mine["change_pct"] <= -threshold).sum()
            ),
            "price_rises": int(
                (mine["change_pct"] >= threshold).sum()
            ),
            "new_products": len(names_today - names_start),
            "removed_products": len(names_start - names_today),
            "biggest_drop": None
        }

        if len(worst) and worst.iloc[0]["change_pct"] < 0:

            row = worst.iloc[0]

            facts["sources"][source]["biggest_drop"] = {
                "product": row["product"],
                "change_pct": float(row["change_pct"]),
                "old_price": float(row["price_start"]),
                "new_price": float(row["price_end"])
            }

    return facts


def facts_to_text(facts):
    """Convert facts into plain English sentences."""

    t = facts["threshold"]

    lines = [
        f"Summary for {facts['period_start']} "
        f"to {facts['period_end']} "
        f"({facts['days']} days)."
    ]

    for source, f in facts["sources"].items():

        sentence = (
            f"{source}: {f['products']} products tracked, "
            f"average price {f['average_price']:.2f}. "
            f"{f['price_drops']} products fell by {t}% or more "
            f"and {f['price_rises']} rose by {t}% or more. "
            f"{f['new_products']} new and "
            f"{f['removed_products']} removed products."
        )

        if f["biggest_drop"]:
            d = f["biggest_drop"]

            sentence += (
                f" Biggest drop: {d['product']} fell "
                f"{abs(d['change_pct']):.1f}% "
                f"from {d['old_price']:.2f} "
                f"to {d['new_price']:.2f}."
            )

        lines.append(sentence)

    return "\n".join(lines)


if __name__ == "__main__":

    history = load_history()

    facts = compute_facts(history)

    print(json.dumps(facts, indent=2))

    print("\n")
    print(facts_to_text(facts))
