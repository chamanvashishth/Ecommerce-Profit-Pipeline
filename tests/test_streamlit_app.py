from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_demo_loads_and_switches_tables():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "streamlit_app.py")).run(timeout=30)
    assert not app.exception
    assert [metric.value for metric in app.metric] == ["2", "3", "3"]
    assert len(app.selectbox[0].options) == 9
    app.selectbox[0].select("customers").run()
    assert not app.exception
    assert "customer_unique_id" in app.dataframe[0].value.columns
