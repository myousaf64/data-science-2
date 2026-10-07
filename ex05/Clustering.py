"""Exercise 05: group the customers so the offers can be targeted.

Each customer is described the same way as in exercise 04: recency,
frequency and monetary value, standardized so no single scale wins.
K-means then cuts them into five groups.

Why five and not the four of the elbow: four is the knee of the curve,
and the fifth group only removes another five percent of the inertia.
But the brief asks for a new customer, an inactive customer and
several loyalty levels, which is five lists to e-mail. Five costs
little and buys one real, nameable audience.

The groups are not numbered, they are named from their own centres:

* inactive, the group that has not bought for the longest time
* new customer, the group with the fewest orders among the rest
* silver, gold, platinum, the other three ranked by what they spend

Two figures: how many customers each group holds, and where the
groups sit when recency is plotted against frequency.

    uv run python ex05/Clustering.py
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
GROUPS = 5
SEED = 42
TIERS = ["silver", "gold", "platinum"]
COLOURS = {
    "inactive": "tab:gray",
    "new customer": "tab:blue",
    "silver": "tab:green",
    "gold": "tab:orange",
    "platinum": "tab:red",
}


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


def name_groups(centres: pd.DataFrame) -> dict[int, str]:
    """Return a business name for every cluster, read from its centre."""
    names: dict[int, str] = {}
    left = list(centres.index)

    inactive = centres.loc[left, "recency"].idxmax()
    names[inactive] = "inactive"
    left.remove(inactive)

    newcomer = centres.loc[left, "frequency"].idxmin()
    names[newcomer] = "new customer"
    left.remove(newcomer)

    by_spend = centres.loc[left, "monetary"].sort_values().index
    for tier, cluster in zip(TIERS, by_spend):
        names[cluster] = tier
    return names


def main() -> None:
    """Build the groups, name them, and draw the two figures."""
    try:
        data = load_customers()
        scaled = StandardScaler().fit_transform(data[FEATURES])
        model = KMeans(n_clusters=GROUPS, random_state=SEED, n_init=10)
        data["cluster"] = model.fit_predict(scaled)
    except (SQLAlchemyError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return

    centres = data.groupby("cluster")[FEATURES].mean()
    data["group"] = data["cluster"].map(name_groups(centres))

    summary = data.groupby("group").agg(
        customers=("user_id", "count"),
        recency=("recency", "mean"),
        frequency=("frequency", "mean"),
        monetary=("monetary", "mean"),
    ).sort_values("customers", ascending=False)
    print(summary.round(2).to_string())

    order = summary.index.tolist()
    figure, axis = plt.subplots(figsize=(9, 5))
    axis.barh(order, summary["customers"],
              color=[COLOURS[name] for name in order])
    axis.set_title("How many customers each group holds")
    axis.set_xlabel("customers")
    figure.tight_layout()

    figure, axis = plt.subplots(figsize=(9, 6))
    for name in order:
        rows = data[data["group"] == name]
        axis.scatter(rows["recency"], rows["frequency"], s=6, alpha=0.35,
                     color=COLOURS[name], label=name)
    axis.set_title("Recency against frequency, one colour per group")
    axis.set_xlabel("days since the last purchase")
    axis.set_ylabel("number of purchases")
    axis.legend(markerscale=3)
    figure.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
