# Ecommerce Profit Pipeline

Which categories generate merchandise revenue, which customers come back, and how do reviews differ when delivery is late? This project will answer those questions from the Brazilian E-Commerce Public Dataset by Olist. Milestone 1 delivers the raw snapshot and fixture CI.

## Run milestone 1

Use Python 3.12. From this directory, run these commands in a Python environment of your choice.

```sh
python -m pip install -r requirements.txt
python load_raw.py --source tests/fixtures --database data/sample.duckdb
python load_raw.py --source tests/fixtures --database data/sample.duckdb
python -m pytest -q
```

Both loads should report nine tables, including two orders, three items, three payments and three reviews. Pytest should report three passing tests. It checks all fixture rows after both loads, rollback after a later source fails, and the missing-input error.

To use real data, extract the nine CSV files from [Olist on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) into data/olist and run the following command. Separate database paths keep sample and full runs independent.

```sh
python load_raw.py --source data/olist --database data/olist.duckdb
```

## Architecture and design

Python loads the nine CSVs into DuckDB's raw schema. Each file is a complete snapshot. The loader replaces all nine tables in one transaction so reruns pick up removals and corrections and a failed refresh preserves the previous snapshot. Raw fields use VARCHAR to retain source text, including leading zeros. Empty CSV fields become SQL NULL. Readers should finish their session before another process writes the database.

The planned dbt-duckdb layers are staging (types and source names), intermediate (order-level payment and review logic), and marts (item fact, customer, product, seller and date dimensions). Streamlit will read the marts. The item key is (order_id, order_item_id). Cohorts use customer_unique_id across orders. Delivery and reviews will be compared at order grain. Keep item price separate from freight and actual payments. Label the future cost seed and all derived profit figures as assumptions.

## Fixture and CI

The nine synthetic CSVs are small enough to inspect. Order o1 has two items, two payments and two reviews to expose accidental multiplication in later joins. Orders o1 and o2 belong to the same buyer through different customer IDs. GitHub Actions installs the pinned dependencies and runs pytest on pushes and pull requests. Commit the contents of this directory at the repository root, including .github. Keep downloaded data under the ignored data directory.

## Findings and limitations

Full-data findings and actions are pending the validated marts. The fixture exercises pipeline behavior only. Later analysis will measure repeat purchasing within the observation window, calculate revenue from item prices, and report an association between lateness and review score. Profit estimates depend on assumed costs.

## Your SQL checkpoint

Write a SELECT against raw.order_items that returns order_id, order_item_id and the row count for every repeated composite key. Run it against the sample database. Expected output is zero rows. Explain why checking order_id alone would flag a legitimate order. Submit the query for review before starting dbt staging.
