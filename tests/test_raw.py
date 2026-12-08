import csv
import shutil
from pathlib import Path

import duckdb
import pytest

from load_raw import TABLES, load_raw


FIXTURE = Path(__file__).parent / "fixtures"


def snapshot(db):
    with duckdb.connect(str(db)) as conn:
        return {
            table: conn.execute(f"SELECT * FROM raw.{table} ORDER BY ALL").fetchall()
            for table in TABLES
        }


def test_repeat_load_matches_every_source(tmp_path):
    db = tmp_path / "test.duckdb"
    expected = {}
    for table, filename in TABLES.items():
        with (FIXTURE / filename).open(newline="") as file:
            rows = csv.reader(file)
            next(rows)
            expected[table] = sorted(tuple(value or None for value in row) for row in rows)
    for _ in range(2):
        load_raw(FIXTURE, db)
        assert snapshot(db) == expected


def test_failed_refresh_restores_previous_snapshot(tmp_path):
    source = shutil.copytree(FIXTURE, tmp_path / "source")
    db = tmp_path / "test.duckdb"
    load_raw(source, db)
    before = snapshot(db)
    with (source / TABLES["customers"]).open("a") as file:
        file.write("c3,buyer3,00001,test,SP\n")
    (source / TABLES["sellers"]).write_bytes(b"seller_id,city\ns1,\xff\n")
    with pytest.raises(duckdb.Error):
        load_raw(source, db)
    assert snapshot(db) == before


def test_missing_input_names_file(tmp_path):
    with pytest.raises(FileNotFoundError, match="olist_orders_dataset.csv"):
        load_raw(tmp_path, tmp_path / "test.duckdb")
