"""Exercise 03: two bar charts about the customers themselves.

1. How many customers place 0 to 10 orders, 10 to 20, and so on. Most
   customers buy a handful of times, a few buy constantly.
2. How many Altairian dollars customers spend in total, in bands.

Both charts count customers, not orders: the height of a bar is a
number of people.

    uv run python ex03/Building.py
"""

import os
import sys

import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

QUERY = """
    SELECT user_id,
           count(*)   AS orders,
           sum(price) AS spent
    FROM customers
    WHERE event_type = 'purchase'
    GROUP BY user_id
"""

ORDER_STEP = 10
ORDER_LIMIT = 40
SPEND_STEP = 50
SPEND_LIMIT = 250


def warehouse():
    """Return an engine pointed at the piscine data warehouse."""
    user = os.environ.get("PGUSER", "myousaf")
    password = os.environ.get("PGPASSWORD", "mysecretpassword")
    host = os.environ.get("PGHOST", "localhost")
    port = os.environ.get("PGPORT", "5432")
    database = os.environ.get("PGDATABASE", "piscineds")
    return create_engine(
        f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}"
    )


def banded_counts(values: pd.Series, step: int, limit: int) -> pd.Series:
    """Return how many customers fall in each band of width `step`.

    Everything at or above `limit` lands in one last open band, so a
    handful of very heavy customers do not stretch the chart flat.
    """
    edges = list(range(0, limit + step, step))
    labels = [f"{low}-{low + step}" for low in edges[:-2]]
    # The last band is open: it also holds everyone above the limit,
    # so its label says so instead of claiming a closed range.
    labels.append(f"{edges[-2]}+")
    banded = pd.cut(values.clip(lower=0, upper=limit - 1), bins=edges,
                    right=False, labels=labels)
    return banded.value_counts().reindex(labels)


def bar(counts: pd.Series, title: str, x_label: str) -> None:
    """Draw one bar chart of customer counts."""
    figure, axis = plt.subplots(figsize=(9, 5))
    axis.bar(counts.index.astype(str), counts.values, color="tab:cyan",
             width=0.9)
    axis.set_title(title)
    axis.set_xlabel(x_label)
    axis.set_ylabel("customers")
    axis.grid(alpha=0.3, axis="y")
    figure.tight_layout()


def main() -> None:
    """Draw the two bar charts."""
    try:
        data = pd.read_sql(QUERY, warehouse())
        if data.empty:
            raise ValueError("no purchase in the warehouse")
        data["spent"] = data["spent"].astype(float)
    except (SQLAlchemyError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return

    print(f"{len(data)} customers bought something")
    orders = banded_counts(data["orders"], ORDER_STEP, ORDER_LIMIT)
    spend = banded_counts(data["spent"], SPEND_STEP, SPEND_LIMIT)
    print("\norders per customer:")
    print(orders.to_string())
    print("\nAltairian dollars spent per customer:")
    print(spend.to_string())

    bar(orders, "Number of orders according to the frequency",
        "frequency, number of orders")
    bar(spend, "Altairian dollars spent on the site by customers",
        "monetary value in A")
    plt.show()


if __name__ == "__main__":
    main()
