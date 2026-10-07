"""Exercise 01: the first look at the purchases.

Only the "purchase" rows count here: a view costs nothing and earns
nothing. Three charts cover October 2022 to the end of February 2023,
February included, because the data warehouse now holds it.

1. How many different customers buy something each day.
2. How many million Altairian dollars the site takes each month.
3. How much an average customer spends per day.

    uv run python ex01/chart.py
"""

import os
import sys

import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

FIRST_DAY = "2022-10-01"
LAST_DAY = "2023-03-01"

QUERY = f"""
    SELECT event_time::date      AS day,
           count(DISTINCT user_id) AS customers,
           sum(price)            AS takings
    FROM customers
    WHERE event_type = 'purchase'
      AND event_time >= DATE '{FIRST_DAY}'
      AND event_time <  DATE '{LAST_DAY}'
    GROUP BY day
    ORDER BY day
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


def load() -> pd.DataFrame:
    """Return one row per day, with the customers and the takings."""
    data = pd.read_sql(QUERY, warehouse(), parse_dates=["day"])
    if data.empty:
        raise ValueError("no purchase in the chosen period")
    data["takings"] = data["takings"].astype(float)
    data["spend_per_customer"] = data["takings"] / data["customers"]
    return data.set_index("day")


def draw_customers(axis, daily: pd.DataFrame) -> None:
    """Draw the number of different buyers per day."""
    axis.plot(daily.index, daily["customers"], color="tab:blue")
    axis.set_ylabel("Number of customers")
    axis.grid(alpha=0.3)


def draw_monthly_takings(axis, daily: pd.DataFrame) -> None:
    """Draw the takings per month, in millions of Altairian dollars."""
    monthly = daily["takings"].resample("MS").sum() / 1e6
    labels = [month.strftime("%b") for month in monthly.index]
    axis.bar(labels, monthly.values, color="tab:cyan", width=0.9)
    axis.set_xlabel("month")
    axis.set_ylabel("total sales in million of A")
    axis.grid(alpha=0.3, axis="y")


def draw_spend_per_customer(axis, daily: pd.DataFrame) -> None:
    """Draw the average spend of one customer per day."""
    axis.fill_between(daily.index, daily["spend_per_customer"],
                      color="tab:cyan", alpha=0.6)
    axis.plot(daily.index, daily["spend_per_customer"], color="tab:cyan")
    axis.set_ylabel("average spend/customers in A")
    axis.grid(alpha=0.3)


def main() -> None:
    """Draw the three charts of the exercise."""
    try:
        daily = load()
    except (SQLAlchemyError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return

    print(f"{len(daily)} days, {daily['takings'].sum():,.2f} A in total")
    for name, draw in (
        ("customers per day", draw_customers),
        ("sales per month", draw_monthly_takings),
        ("average spend per customer", draw_spend_per_customer),
    ):
        figure, axis = plt.subplots(figsize=(10, 5))
        draw(axis, daily)
        axis.set_title(name)
        figure.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
