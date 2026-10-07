"""Exercise 00: what people actually do on the site.

A pie chart of the event types in the data warehouse of module 01.
It answers the first question an analyst asks: of everything that
happens on the site, how much of it is browsing, and how much of it
is money.

    uv run python ex00/pie.py
"""

import os
import sys

import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

QUERY = """
    SELECT event_type, count(*) AS events
    FROM customers
    GROUP BY event_type
    ORDER BY events DESC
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


def main() -> None:
    """Draw the pie chart of the event types."""
    try:
        data = pd.read_sql(QUERY, warehouse())
        if data.empty:
            raise ValueError("the customers table is empty")
    except (SQLAlchemyError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return

    total = data["events"].sum()
    print(f"{total} events in the warehouse")
    for row in data.itertuples():
        print(f"  {row.event_type:<18}{row.events:>10}"
              f"{100 * row.events / total:>8.1f}%")

    figure, axis = plt.subplots(figsize=(8, 7))
    axis.pie(data["events"], labels=data["event_type"], autopct="%1.1f%%",
             startangle=90, counterclock=False)
    axis.set_title("What people do on the site")
    figure.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
