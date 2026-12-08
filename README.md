# Ecommerce Profit Pipeline

A shopper spends R$100 on two products. The marketplace records the items, freight, payments and reviews in separate files. How do you put the order back together and still get R$100?

This project uses Olist’s Brazilian marketplace data to measure category revenue, estimate profit under explicit cost assumptions, and study repeat purchases and delivery ratings. **The raw warehouse runs today.** The analytical models and dashboard are the next milestones.

![Animated receipt for synthetic order o1. Its two items cost R$40 and R$60. Joining two payments doubles their sum to R$200. Joining two reviews doubles it again to R$400. The two original item keys total R$100.](docs/images/order-receipt.gif)

### Read the receipt

In the [synthetic order items](tests/fixtures/olist_order_items_dataset.csv), order `o1` contains **R$40 + R$60 in merchandise** and **R$4 + R$6 in freight**. The [payments file](tests/fixtures/olist_order_payments_dataset.csv) balances to the cent: R$80 on a card plus a R$30 voucher covers the R$110 bill. The [reviews file](tests/fixtures/olist_order_reviews_dataset.csv) holds two ratings for that delivery.

Join those three files on order ID and each item appears four times. That explains the R$400 in the animation. The design rule follows directly: sum merchandise at **one row per order and item number**. Handle payments and reviews at order level before bringing them alongside sales.

## What you can run

| Component | What happens |
| --- | --- |
| [Python loader](load_raw.py) | Reads the nine CSVs and replaces nine tables in DuckDB’s `raw` schema in one transaction. A bad input file rolls the refresh back. |
| [Test fixture](tests/fixtures/) | Two orders share a buyer. One order has multiple items, payments and reviews. Every source row fits on screen. |
| [Fixture checks](tests/test_raw.py) | Compare every row after two loads, exercise rollback, and check the missing-file error. [GitHub Actions](.github/workflows/test.yml) runs them on pushes and pull requests. |

Raw values stay as text so a ZIP prefix such as `01001` survives ingestion. Types and business rules belong in staging.

### Try it with Python 3.12

```sh
git clone https://github.com/chamanvashishth/Ecommerce-Profit-Pipeline.git
cd Ecommerce-Profit-Pipeline
python -m pip install -r requirements.txt
python load_raw.py --source tests/fixtures --database data/sample.duckdb
python -m pytest -q
```

**Expected check:** nine table counts, including two orders, three items, three payments and three reviews. Run the loader again against the same database to get the same counts. The test suite should report `3 passed`.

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

### Dashboard deployment

The planned host is [Streamlit Community Cloud](https://share.streamlit.io/). The repository currently runs as a command-line pipeline. Once the dashboard is built, its deployment settings will be branch `main` and entrypoint `streamlit_app.py`. The hosted app will need its dependencies and access to validated marts because local DuckDB files are excluded from Git. [Deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
