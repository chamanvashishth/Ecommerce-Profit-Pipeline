from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import streamlit as st

from load_raw import TABLES, load_raw


FIXTURES = Path(__file__).resolve().parent / "tests" / "fixtures"


@st.cache_data
def load_demo():
    with TemporaryDirectory() as folder:
        database = Path(folder) / "sample.duckdb"
        counts = load_raw(FIXTURES, database)
        with duckdb.connect(str(database), read_only=True) as conn:
            previews = {
                name: conn.execute(f"SELECT * FROM raw.{name} ORDER BY ALL LIMIT 20").df()
                for name in TABLES
            }
    return counts, previews


st.set_page_config(page_title="Ecommerce Profit Pipeline", layout="wide")
st.title("Ecommerce Profit Pipeline")
st.caption("Raw warehouse explorer · Synthetic Olist sample")
counts, previews = load_demo()
for column, (label, table) in zip(
    st.columns(3), [("Orders", "orders"), ("Order items", "order_items"), ("Payments", "order_payments")]
):
    column.metric(label, counts[table])

table = st.selectbox("Explore a raw table", ["order_items", *sorted(TABLES.keys() - {"order_items"})])
st.caption(f"raw.{table} · {counts[table]} rows")
st.dataframe(previews[table], hide_index=True, use_container_width=True)
st.write("Follow order o1 through order_items, order_payments and order_reviews to see how one purchase appears in three tables.")
