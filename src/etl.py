"""
ETL step: load the raw export, clean it up, and write a tidy dataset that the
analysis step can rely on.

Cleaning done here:
  - drop exact duplicate rows
  - normalize `region` casing
  - fill missing `unit_price` with the median price for that product
  - derive `revenue` = quantity * unit_price * (1 - discount)
  - parse `order_date` into a real date and derive `order_month`
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def load_raw(path=ROOT / "data" / "sales_data_raw.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates().copy()
    df["region"] = df["region"].str.title()

    df["unit_price"] = df.groupby("product")["unit_price"].transform(
        lambda s: s.fillna(s.median())
    )

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)

    df["revenue"] = df["quantity"] * df["unit_price"] * (1 - df["discount"])
    df["revenue"] = df["revenue"].round(2)

    return df.reset_index(drop=True)


if __name__ == "__main__":
    raw = load_raw()
    print(f"Loaded {len(raw)} raw rows")

    cleaned = clean(raw)
    print(f"{len(cleaned)} rows after cleaning ({len(raw) - len(cleaned)} duplicates removed)")

    cleaned.to_csv(ROOT / "data" / "sales_data_clean.csv", index=False)
    print("Wrote data/sales_data_clean.csv")
