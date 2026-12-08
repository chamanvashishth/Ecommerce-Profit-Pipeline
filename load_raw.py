import argparse
from pathlib import Path

import duckdb


TABLES = {
    name: f"olist_{name}_dataset.csv"
    for name in (
        "customers", "geolocation", "orders", "order_items", "order_payments",
        "order_reviews", "products", "sellers",
    )
}
TABLES["product_category_name_translation"] = "product_category_name_translation.csv"


def load_raw(source: Path, database: Path) -> dict[str, int]:
    missing = [filename for filename in TABLES.values() if not (source / filename).is_file()]
    if missing:
        raise FileNotFoundError("Missing Olist inputs: " + ", ".join(missing))

    database.parent.mkdir(parents=True, exist_ok=True)
    counts = {}
    with duckdb.connect(str(database)) as conn:
        conn.execute("BEGIN TRANSACTION")
        try:
            conn.execute("CREATE SCHEMA IF NOT EXISTS raw")
            for table, filename in TABLES.items():
                conn.execute(
                    f"CREATE OR REPLACE TABLE raw.{table} AS "
                    "SELECT * FROM read_csv(?, header=true, all_varchar=true, "
                    "delim=',', quote='\"', escape='\"', strict_mode=true)",
                    [str(source / filename)],
                )
                counts[table] = conn.execute(f"SELECT count(*) FROM raw.{table}").fetchone()[0]
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Replace the nine Olist raw tables atomically.")
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--database", type=Path, required=True)
    args = parser.parse_args()
    for name, count in load_raw(args.source, args.database).items():
        print(f"raw.{name} {count}")
