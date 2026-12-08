# Ecommerce Profit Pipeline

![Python 3.12](https://img.shields.io/badge/Python-3.12-356786) ![DuckDB raw storage](https://img.shields.io/badge/DuckDB-raw%20storage-876014) ![pytest fixture tests](https://img.shields.io/badge/pytest-fixture%20tests-246758) [![GitHub Actions fixture checks](https://github.com/chamanvashishth/Ecommerce-Profit-Pipeline/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/chamanvashishth/Ecommerce-Profit-Pipeline/actions/workflows/test.yml)

**Sample app** · Streamlit raw-table explorer · **Planned models** · dbt-duckdb

A shopper spends R$100 on two products. The marketplace records the items, freight, payments and reviews in separate files. How do you put the order back together and still get R$100?

This project uses Olist’s Brazilian marketplace data to measure category revenue, estimate profit under explicit cost assumptions, and study repeat purchases and delivery ratings. The raw warehouse and Streamlit sample explorer run today. The analytical models and business dashboard are planned.

![Animated receipt for synthetic order o1. Its two items cost R$40 and R$60. Joining two payments doubles their sum to R$200. Joining two reviews doubles it again to R$400. The two original item keys total R$100.](docs/images/order-receipt.gif)

### Read the receipt

In the [synthetic order items](tests/fixtures/olist_order_items_dataset.csv), order `o1` contains **R$40 + R$60 in merchandise** and **R$4 + R$6 in freight**. The [payments file](tests/fixtures/olist_order_payments_dataset.csv) balances to the cent: R$80 on a card plus a R$30 voucher covers the R$110 bill. The [reviews file](tests/fixtures/olist_order_reviews_dataset.csv) holds two ratings for that delivery.

Join those three files on order ID and each item appears four times. That explains the R$400 in the animation. The design rule follows directly: sum merchandise at **one row per order and item number**. Handle payments and reviews at order level before bringing them alongside sales.

## What happens when you run the loader?

![Five stages of a raw refresh. Python checks the files, DuckDB loads them in a transaction and commits. A repeat load keeps three item rows. A failed refresh rolls back and preserves the same three rows.](docs/images/raw-refresh.gif)

Follow the **saved database** on the right. The middle column shows the work DuckDB is doing. A change becomes part of the saved snapshot only when the whole refresh succeeds.

| Point in the run | What happens behind the scenes |
| --- | --- |
| Before opening DuckDB | Python checks for all nine expected filenames. If one is missing, the error names it and the run stops. |
| While reading the CSVs | DuckDB starts one transaction, creates the raw schema if needed, replaces each table and counts its rows. Columns stay as text so a ZIP prefix like `01001` keeps its leading zero. |
| When every file succeeds | DuckDB commits the nine tables together. Python then prints the row counts. Running the same files again replaces the same rows. |
| If a file fails midway | DuckDB rolls back the entire transaction. Even tables processed before the failure return to their previous state. |

**On GitHub:** Every push and pull request runs the fixture tests in a fresh environment. They compare every row after two loads, deliberately break a later input to verify rollback, and check the missing-file error. [Loader implementation](load_raw.py) · [Test cases](tests/test_raw.py) · [CI workflow](.github/workflows/test.yml)

### Try it with Python 3.12

```sh
git clone https://github.com/chamanvashishth/Ecommerce-Profit-Pipeline.git
cd Ecommerce-Profit-Pipeline
python -m pip install -r requirements.txt
python load_raw.py --source tests/fixtures --database data/sample.duckdb
python -m pytest -q
```

**Expected check:** nine table counts, including two orders, three items, three payments and three reviews. Run the loader again against the same database to get the same counts. The test suite should report `4 passed`.

For a full load, extract the nine [Olist CSVs from Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) into `data/olist/` with their original names. Use a separate database for this run:

```sh
python load_raw.py --source data/olist --database data/olist.duckdb
```

## What the warehouse will answer

| Business question | Calculation and interpretation |
| --- | --- |
| Which categories bring in sales, and which retain the most after costs? | Sum item prices by category and reconcile the total to raw item revenue. Subtract costs from a labelled assumptions file to estimate profit. Freight stays separate. |
| Which buyers shop again? | Follow each `customer_unique_id` from its first observed purchase month. Count distinct buyers returning in each later month. Recent cohorts have less time to return. |
| How do customers rate late deliveries? | Compare late and on-time deliveries at one row per order, with a consistent rule for multiple reviews. A score gap can guide investigation into delivery problems. It cannot establish their cause. |

### Planned model structure

```mermaid
flowchart TD
    raw["DuckDB · nine raw tables"] --> stg["Staging · type dates and amounts"]
    stg --> items["Items · preserve each sale"]
    stg --> orders["Orders · resolve payments and reviews"]
    items --> marts["Marts · sales, buyers and deliveries"]
    orders --> marts
    costs["Assumed product costs"] --> marts
    marts --> app["Streamlit · explore the results"]
    classDef live fill:#c5edda,stroke:#28765c,color:#123a30
    classDef model fill:#e1ecff,stroke:#506a9d,color:#182e50
    classDef assumption fill:#ffe2b9,stroke:#98602b,color:#50301c
    classDef dashboard fill:#eadcf7,stroke:#796091,color:#362449
    class raw live
    class stg,items,orders,marts model
    class costs assumption
    class app dashboard
```

The item fact, `fct_order_items`, will link to customer, product, seller and date dimensions. Its checks will cover unique item keys, required fields, dimension relationships and revenue reconciliation. Full-dataset findings and recommended actions are pending those checks. All figures in the animated receipt come from the synthetic fixture.

### Run or deploy the sample explorer

After installing the requirements, run `python -m streamlit run streamlit_app.py`. The app loads the nine committed synthetic CSVs with the same DuckDB loader as the command-line pipeline. Choose a raw table to inspect its rows. The fixture starts with two orders, three items and three payments.

On [Streamlit Community Cloud](https://share.streamlit.io/), select repository `chamanvashishth/Ecommerce-Profit-Pipeline`, branch `main`, main file `streamlit_app.py` and Python 3.12. The demo builds a temporary database on startup and needs no Kaggle credentials. Full-data analytics and estimated profit are future milestones.
