"""Exercise 02: the spread of the prices, drawn as box plots.

Three box plots:

1. Every purchase price. The whiskers reach far, because a handful of
   items cost a hundred times the median.
2. The same data with the outliers hidden, so the box itself becomes
   readable. Nothing is filtered: the values are all still there, the
   drawing just stops showing the fliers.
3. The average price a customer pays, one value per customer.

    uv run python ex02/mustache.py
"""

import os
import sys

import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

PRICES_QUERY = """
    SELECT price
    FROM customers
    WHERE event_type = 'purchase'
"""

BASKETS_QUERY = """
    SELECT user_id, avg(price) AS basket
    FROM customers
    WHERE event_type = 'purchase'
    GROUP BY user_id
"""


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


def summary(values: pd.Series) -> str:
    """Return the describe table with plain decimals, not exponents."""
    return values.describe().apply(lambda v: f"{v:f}").to_string()


def box(values: pd.Series, title: str, label: str,
        show_fliers: bool) -> None:
    """Draw one horizontal box plot of the given values."""
    figure, axis = plt.subplots(figsize=(10, 3))
    axis.boxplot(values, orientation="horizontal",
                 showfliers=show_fliers,
                 widths=0.5, patch_artist=True,
                 boxprops={"facecolor": "tab:green", "alpha": 0.6},
                 medianprops={"color": "black"})
    axis.set_title(title)
    axis.set_xlabel(label)
    axis.set_yticks([])
    axis.grid(alpha=0.3, axis="x")
    figure.tight_layout()


def main() -> None:
    """Print the summary and draw the three box plots."""
    try:
        engine = warehouse()
        prices = pd.read_sql(PRICES_QUERY, engine)["price"].astype(float)
        baskets = pd.read_sql(BASKETS_QUERY, engine)["basket"].astype(float)
        if prices.empty:
            raise ValueError("no purchase in the warehouse")
    except (SQLAlchemyError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return

    print(summary(prices))
    print()
    print("average basket price per customer:")
    print(summary(baskets))

    box(prices, "Price of the items purchased", "price in A", True)
    box(prices, "Price of the items purchased, outliers hidden",
        "price in A", False)
    box(baskets, "Average basket price per customer",
        "average price in A", False)
    plt.show()


if __name__ == "__main__":
    main()
