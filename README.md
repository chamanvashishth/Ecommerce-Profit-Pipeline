# Ecommerce Profit Pipeline

**What sold, who came back, and did late orders receive lower ratings?** This project uses Olist’s Brazilian marketplace data to help a retail team answer those questions. It also aims to estimate how much of each sale remains after assumed product costs.

```mermaid
flowchart TD
    O["A shopper places an order"]
    O --> I["Items and prices"]
    O --> B["Buyer and purchase date"]
    O --> D["Delivery date and reviews"]
    I --> R["Which categories earn revenue?"]
    B --> C["Which buyers shop again?"]
    D --> S["Do late orders get lower ratings?"]
    R --> P["With assumed costs, what profit is left?"]
```

**Available today:** A Python loader brings nine CSV files into DuckDB in one transaction. A small synthetic dataset lets anyone try it, and GitHub Actions checks each push. The business metrics and Streamlit dashboard are planned.

## Why counting an order is harder than it looks

Consider order `o1` from the [sample data](tests/fixtures/). The shopper bought two items, split the payment and left two review records.

| What happened | Records for this order | What they tell us |
| --- | --- | --- |
| Two items sold | R$40 + R$60 | R$100 merchandise revenue |
| Freight charged | R$4 + R$6 | R$10 shipping |
| Payment split | R$80 by card + R$30 by voucher | R$110 collected |
| Two reviews recorded | 2 stars and 3 stars | Two scores for one delivery |

Joining items, payments and reviews on order ID creates **2 × 2 × 2 = 8 rows**. Adding the item prices across those rows produces **R$400** for a sale worth **R$100**. The planned item table will count each item once. Payment and review records will be handled separately at the order level.

## From CSV files to a dashboard

```mermaid
flowchart TD
    subgraph built["Available today"]
        A["Olist CSVs or synthetic fixtures"] --> B["Python loader"]
        B --> C["DuckDB raw tables"]
    end
    subgraph planned["Planned"]
        D["dbt staging: type amounts and dates"] --> E["Intermediate models: resolve payments and reviews"]
        E --> F["Marts: sales, repeat purchases and delivery ratings"]
        G["Seed file: assumed product costs"] --> F
        F --> H["Streamlit dashboard"]
    end
    C --> D
```

The loader replaces all nine raw tables together. A corrected source file is reflected on the next run, and a failed refresh preserves the previous snapshot. Raw columns retain text values, including leading zeros in ZIP code prefixes.

## What the metrics will mean

| Metric | How it will be calculated | Decision it can inform |
| --- | --- | --- |
| Category revenue | Sum item prices by product category. Keep freight separate and check the total against raw item prices. | Which categories deserve a closer look at pricing or assortment? |
| Estimated profit | Subtract costs from a clearly labelled assumption file from merchandise revenue. | Which categories still look attractive if assumed costs rise? |
| Repeat purchases | Group buyers by first observed purchase month using `customer_unique_id`, then count distinct buyers who return in later months. | Which customer groups warrant a retention experiment? |
| Delivery and ratings | Compare review scores for late and on-time orders using one consistently selected review per order. | Where should operations investigate the delivery experience? |

The planned sales fact, `fct_order_items`, will contain one row per `(order_id, order_item_id)` and link to customer, product, seller and date dimensions. Tests will check the item key, required fields, dimension relationships and revenue reconciliation.

**Interpretation limits:** Repeat purchasing is observable only within the dataset’s time window. Delivery comparisons show an association. Profit depends on assumed costs. Full-data findings and actions will be published after the models pass validation.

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
