# Business intelligence platform (module 2)

Sales dashboards and customer segmentation for targeted offers.

## Technical details

42 Abu Dhabi, Data Science Piscine, module 2: data visualization.

| Exercise | File | What it does |
|---|---|---|
| ex00 | `pie.py` | What people do on the site, as a pie chart |
| ex01 | `chart.py` | First look at the purchases over time |
| ex02 | `mustache.py` | Price spread as box plots |
| ex03 | `Building.py` | Two bar charts about the customers |
| ex04 | `elbow.py` | Elbow method to choose the number of segments |
| ex05 | `Clustering.py` | Customer segments for targeted offers |

Stack: Python, pandas, matplotlib, seaborn, scikit-learn, SQLAlchemy. The data is read from the database of [data-science-0](https://github.com/myousaf64/data-science-0).

```sh
uv sync
uv run python ex00/pie.py
```
