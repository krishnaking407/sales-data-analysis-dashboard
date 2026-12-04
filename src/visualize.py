"""
Builds the chart set for the dashboard: monthly revenue trend, top products,
and revenue split by region. Saved as PNGs under reports/.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from analysis import run_queries

REPORTS = Path(__file__).resolve().parent.parent / "reports"


def plot_monthly_revenue(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(df["order_month"], df["revenue"], marker="o", color="#13497a")
    ax.set_title("Monthly Revenue")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(REPORTS / "monthly_revenue.png", dpi=150)
    plt.close(fig)


def plot_top_products(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(df["product"], df["revenue"], color="#1f8a70")
    ax.set_title("Top 5 Products by Revenue")
    ax.set_xlabel("Revenue")
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(REPORTS / "top_products.png", dpi=150)
    plt.close(fig)


def plot_revenue_by_region(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.pie(df["revenue"], labels=df["region"], autopct="%1.0f%%",
           colors=["#13497a", "#1f8a70", "#e8833a", "#8a1f5a"])
    ax.set_title("Revenue by Region")
    fig.tight_layout()
    fig.savefig(REPORTS / "revenue_by_region.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    results = run_queries()
    plot_monthly_revenue(results["monthly_revenue"])
    plot_top_products(results["top_products"])
    plot_revenue_by_region(results["revenue_by_region"])
    print("Wrote charts to reports/")
