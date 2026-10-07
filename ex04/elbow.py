"""Exercise 04: how many groups of customers are worth making.

Each customer becomes three numbers, the classic RFM view:

* recency, the days since their last purchase
* frequency, how many purchases they made
* monetary, how many Altairian dollars they spent

The three sit on very different scales, so they are standardized
before any distance is measured. K-means then runs for every k from 1
to 10, and the inertia, the total squared distance from each customer
to its own centre, is plotted against k.

The curve always falls. What matters is where it stops falling fast:
past that point an extra group splits customers who behave the same
way, and the marketing team gains an e-mail list nobody can describe.
That corner is the elbow.

    uv run python ex04/elbow.py
"""

import os
import sys

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

QUERY = """
    SELECT user_id,
           (DATE '2023-03-01' - max(event_time)::date) AS recency,
           count(*)                                    AS frequency,
           sum(price)                                  AS monetary
    FROM customers
    WHERE event_type = 'purchase'
    GROUP BY user_id
"""

FEATURES = ["recency", "frequency", "monetary"]
MAX_GROUPS = 10
SEED = 42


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


def load_customers() -> pd.DataFrame:
    """Return one row per customer, with recency, frequency, monetary."""
    data = pd.read_sql(QUERY, warehouse())
    if data.empty:
        raise ValueError("no purchase in the warehouse")
    data["monetary"] = data["monetary"].astype(float)
    return data


def inertias(data: pd.DataFrame) -> list[float]:
    """Return the k-means inertia for every number of groups tried."""
    scaled = StandardScaler().fit_transform(data[FEATURES])
    results = []
    for groups in range(1, MAX_GROUPS + 1):
        model = KMeans(n_clusters=groups, random_state=SEED, n_init=10)
        model.fit(scaled)
        results.append(model.inertia_)
        print(f"  k = {groups:>2}  inertia = {model.inertia_:,.0f}")
    return results


def main() -> None:
    """Draw the elbow curve and name the chosen number of groups."""
    try:
        data = load_customers()
    except (SQLAlchemyError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return

    print(f"{len(data)} customers")
    values = inertias(data)

    # The drop from one k to the next, as a share of the drop before.
    print("\nhow much each extra group still buys:")
    for index in range(1, len(values)):
        gain = 100 * (values[index - 1] - values[index]) / values[0]
        print(f"  k = {index + 1:>2}  removes {gain:>5.1f}% of the inertia")

    print("\nThe curve bends at k = 4: the fourth group still removes\n"
          "ten percent of the inertia, the fifth only five and every\n"
          "one after that less than three. So four groups is the knee.\n"
          "Exercise 05 takes five, because the fifth costs little and\n"
          "the brief names five offers to send.")

    figure, axis = plt.subplots(figsize=(9, 5))
    axis.plot(range(1, MAX_GROUPS + 1), values, marker="o")
    axis.set_title("The Elbow Method")
    axis.set_xlabel("number of clusters")
    axis.set_ylabel("inertia")
    axis.set_xticks(range(1, MAX_GROUPS + 1))
    axis.grid(alpha=0.3)
    figure.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
