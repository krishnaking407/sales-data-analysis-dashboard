import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from analysis import run_queries_on  # noqa: E402
from etl import clean  # noqa: E402


@pytest.fixture
def raw():
    return pd.DataFrame(
        {
            "order_id": ["A1", "A2", "A2", "A3", "A4"],
            "order_date": ["2024-01-05", "2024-01-20", "2024-01-20", "2024-02-02", "2024-02-10"],
            "region": ["north", "North", "North", "East", "East"],
            "category": ["Stationery"] * 5,
            "product": ["Pen Set", "Pen Set", "Pen Set", "Pen Set", "Notebook"],
            "customer_segment": ["Consumer", "Corporate", "Corporate", "Consumer", "Consumer"],
            "quantity": [1, 2, 2, 3, 4],
            "unit_price": [100.0, 200.0, 200.0, None, 50.0],
            "discount": [0.0, 0.1, 0.1, 0.0, 0.5],
        }
    )


def test_exact_duplicates_are_dropped(raw):
    assert len(clean(raw)) == len(raw) - 1


def test_region_casing_is_normalised(raw):
    assert set(clean(raw)["region"]) == {"North", "East"}


def test_missing_price_filled_with_product_median(raw):
    out = clean(raw)
    # Pen Set prices after dedup: 100, 200, NaN -> median 150
    filled = out.loc[out["order_id"] == "A3", "unit_price"].iloc[0]
    assert filled == 150.0
    assert out["unit_price"].notna().all()


def test_revenue_formula(raw):
    out = clean(raw).set_index("order_id")
    assert out.loc["A2", "revenue"] == pytest.approx(2 * 200 * 0.9)
    assert out.loc["A4", "revenue"] == pytest.approx(4 * 50 * 0.5)


def test_order_month_derived(raw):
    assert set(clean(raw)["order_month"]) == {"2024-01", "2024-02"}


def test_sql_totals_match_dataframe_total(raw):
    out = clean(raw)
    results = run_queries_on(out)
    assert results["revenue_by_region"]["revenue"].sum() == pytest.approx(out["revenue"].sum(), abs=0.05)
    assert results["monthly_revenue"]["revenue"].sum() == pytest.approx(out["revenue"].sum(), abs=0.05)


def test_committed_clean_data_has_no_missing_prices():
    root = Path(__file__).resolve().parent.parent
    df = pd.read_csv(root / "data" / "sales_data_clean.csv")
    assert df["unit_price"].notna().all()
    assert not df.duplicated().any()
