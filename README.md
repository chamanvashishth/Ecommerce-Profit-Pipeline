# Ecommerce Profit Pipeline

An analytics project using Olist's Brazilian ecommerce data to study repeat purchases, category revenue and the relationship between late delivery and customer reviews.

**Current milestone:** The Python loader imports all nine CSVs into DuckDB. GitHub Actions tests the load on a small synthetic dataset. The dbt models, profit estimates and Streamlit dashboard are planned.

## Run the sample

Use Python 3.12. Clone the repository and run these commands from its root, preferably in a virtual environment.

```sh
git clone https://github.com/chamanvashishth/Ecommerce-Profit-Pipeline.git
cd Ecommerce-Profit-Pipeline
python -m pip install -r requirements.txt
python load_raw.py --source tests/fixtures --database data/sample.duckdb
python -m pytest -q
```

The loader prints a row count for each of nine tables. The sample contains two orders, three items, three payments and three reviews. Repeat the load command to check that the counts stay the same. Expect three passing tests covering row-for-row agreement on reruns, rollback after a failed refresh and a missing input file.

## Run with the Olist dataset

Download and extract the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Place the nine CSVs directly in `data/olist/` with their original filenames, then run:

```sh
python load_raw.py --source data/olist --database data/olist.duckdb
```

The sample and full runs write separate database files. The downloaded data and generated databases are excluded from Git.

## How the pipeline works

| Layer | Responsibility | Status |
| --- | --- | --- |
| Raw | Load nine source snapshots into the DuckDB `raw` schema | Implemented |
| Staging | Cast timestamps and monetary amounts, and standardize source column names | Planned |
| Intermediate | Resolve multiple payments and reviews per order before using them with item data | Planned |
| Marts | Build `fct_order_items` at one row per `(order_id, order_item_id)`, with customer, product, seller and date dimensions | Planned |
| Dashboard | Read validated marts in Streamlit | Planned |

Each refresh replaces all nine raw tables in one transaction. This picks up corrections and deletions. A failure partway through the refresh restores the previous snapshot. Raw columns use text to preserve source values such as ZIP code prefixes with leading zeros.

## Analysis and limitations

| Question | Planned calculation |
| --- | --- |
| Which customers return? | Group buyers by first observed purchase month using `customer_unique_id`. Count distinct returning buyers in subsequent months. |
| Which categories generate revenue? | Sum item prices by product category and reconcile the total to raw item prices. Track freight and payments separately. |
| How do reviews differ for late deliveries? | Compare scores for late and on-time deliveries at order grain, using one consistently selected review per order. Interpret the difference as an association. |

The fixture deliberately gives one order two items, two payments and two reviews. Joining all three tables directly would count each item's price four times. Future mart checks will cover unique grain, required keys, dimension relationships and revenue reconciliation.

Profit will be an estimate based on an explicitly labelled assumed-cost seed. Full-data findings and recommended actions are pending validation. The synthetic fixture supports testing only.

## Deployment

**Today:** Run the loader locally and use GitHub Actions for fixture checks on pushes and pull requests. The loader is a command-line program.

**Dashboard milestone:** Deploy the dashboard on [Streamlit Community Cloud](https://share.streamlit.io/). First add a root-level `streamlit_app.py`, declare its dependencies and give the hosted app access to the validated marts. The local `data/` directory is excluded from Git, so the hosted app needs its own data source. A reproducible portfolio demo can build sample marts from the committed fixtures and label them as synthetic.

Once the app runs locally with `python -m streamlit run streamlit_app.py`, choose **Create app** in Community Cloud. Select `chamanvashishth/Ecommerce-Profit-Pipeline`, branch `main` and entrypoint `streamlit_app.py`. [Streamlit deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## Repository guide

- [Raw loader](load_raw.py)
- [Synthetic CSV fixtures](tests/fixtures/)
- [Loader tests](tests/test_raw.py)
- [GitHub Actions workflow](.github/workflows/test.yml)
- [Pinned dependencies](requirements.txt)
