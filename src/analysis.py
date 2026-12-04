"""
Loads the cleaned data into an in-memory SQLite database and runs a set of
SQL queries to answer the standard "sales dashboard" questions:
  - monthly revenue trend
  - top performing products
  - revenue by region
  - revenue by customer segment

Results are printed and also written to reports/summary.md so they can be
checked without re-running the script.
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

QUERIES = {
    "monthly_revenue": """
        SELECT order_month, ROUND(SUM(revenue), 2) AS revenue
        FROM sales
        GROUP BY order_month
        ORDER BY order_month;
    """,
    "top_products": """
        SELECT product, ROUND(SUM(revenue), 2) AS revenue, SUM(quantity) AS units_sold
        FROM sales
        GROUP BY product
        ORDER BY revenue DESC
        LIMIT 5;
    """,
    "revenue_by_region": """
        SELECT region, ROUND(SUM(revenue), 2) AS revenue
        FROM sales
        GROUP BY region
        ORDER BY revenue DESC;
    """,
    "revenue_by_segment": """
        SELECT customer_segment, ROUND(SUM(revenue), 2) AS revenue
        FROM sales
        GROUP BY customer_segment
        ORDER BY revenue DESC;
    """,
}


def run_queries(csv_path=ROOT / "data" / "sales_data_clean.csv") -> dict[str, pd.DataFrame]:
    df = pd.read_csv(csv_path)
    return run_queries_on(df)


def run_queries_on(df: pd.DataFrame) -> dict[str, pd.DataFrame]:

    conn = sqlite3.connect(":memory:")
    df.to_sql("sales", conn, index=False)

    results = {name: pd.read_sql(sql, conn) for name, sql in QUERIES.items()}
    conn.close()
    return results


def write_summary(results: dict[str, pd.DataFrame], path=ROOT / "reports" / "summary.md") -> None:
    lines = ["# Sales analysis summary\n"]
    titles = {
        "monthly_revenue": "Monthly revenue",
        "top_products": "Top 5 products by revenue",
        "revenue_by_region": "Revenue by region",
        "revenue_by_segment": "Revenue by customer segment",
    }
    for key, title in titles.items():
        lines.append(f"## {title}\n")
        lines.append(results[key].to_markdown(index=False))
        lines.append("")

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    results = run_queries()
    for name, table in results.items():
        print(f"\n--- {name} ---")
        print(table.to_string(index=False))

    write_summary(results)
    print("\nWrote reports/summary.md")
