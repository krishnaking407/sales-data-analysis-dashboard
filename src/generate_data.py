"""
Generates a synthetic retail sales dataset used for this project.

The dataset is synthetic (not scraped or copied from a real company), built to
resemble a typical retail sales export: one row per order line, with messy bits
(duplicate rows, a few missing values, inconsistent region casing) added on
purpose so the ETL step has real cleaning work to do.
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

random.seed(42)

REGIONS = ["North", "South", "East", "West"]
CATEGORIES = {
    "Furniture": ["Office Chair", "Bookcase", "Desk", "Sofa"],
    "Electronics": ["Headphones", "Monitor", "Keyboard", "Webcam"],
    "Stationery": ["Notebook", "Pen Set", "Sticky Notes", "Binder"],
}
SEGMENTS = ["Consumer", "Corporate", "Home Office"]

START = date(2024, 1, 1)
END = date(2024, 12, 31)
N_ROWS = 2400


def random_date():
    delta = (END - START).days
    return START + timedelta(days=random.randint(0, delta))


def build_rows():
    rows = []
    for i in range(1, N_ROWS + 1):
        category = random.choice(list(CATEGORIES))
        product = random.choice(CATEGORIES[category])
        region = random.choice(REGIONS)
        # sprinkle in inconsistent casing to simulate dirty source data
        if random.random() < 0.08:
            region = region.lower()

        quantity = random.randint(1, 8)
        unit_price = round(random.uniform(8, 450), 2)
        discount = random.choice([0, 0, 0, 0.05, 0.1, 0.15])

        row = {
            "order_id": f"ORD-{i:05d}",
            "order_date": random_date().isoformat(),
            "region": region,
            "category": category,
            "product": product,
            "customer_segment": random.choice(SEGMENTS),
            "quantity": quantity,
            "unit_price": unit_price,
            "discount": discount,
        }
        rows.append(row)

    # a few missing values, on purpose
    for _ in range(40):
        idx = random.randrange(len(rows))
        rows[idx]["unit_price"] = None

    # a handful of exact duplicate rows, on purpose
    for _ in range(25):
        rows.append(dict(random.choice(rows)))

    return rows


if __name__ == "__main__":
    df = pd.DataFrame(build_rows())
    out = ROOT / "data" / "sales_data_raw.csv"
    out.parent.mkdir(exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Wrote {len(df)} rows to data/sales_data_raw.csv")
