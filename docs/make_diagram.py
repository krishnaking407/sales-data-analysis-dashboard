"""Draws docs/architecture.png (run: python docs/make_diagram.py)."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent / "architecture.png"
BOXES = [
    ("generate_data.py", "synthetic raw export", "#e8eef5"),
    ("etl.py", "dedupe - fix casing -\nfill prices - revenue", "#d6e6f2"),
    ("analysis.py", "SQL aggregates\n(SQLite)", "#d9efe6"),
    ("visualize.py", "charts (matplotlib)", "#fbe9d8"),
]
FILES = ["data/sales_data_raw.csv", "data/sales_data_clean.csv", "reports/summary.md", "reports/*.png"]

fig, ax = plt.subplots(figsize=(11, 3.2))
ax.set_xlim(0, 11); ax.set_ylim(0, 3.2); ax.axis("off")
for i, ((name, sub, col), f) in enumerate(zip(BOXES, FILES)):
    x = 0.2 + i * 2.7
    ax.add_patch(FancyBboxPatch((x, 1.2), 2.2, 1.4, boxstyle="round,pad=0.05", fc=col, ec="#13497a", lw=1.5))
    ax.text(x + 1.1, 2.2, name, ha="center", va="center", fontsize=11, weight="bold", color="#13497a")
    ax.text(x + 1.1, 1.65, sub, ha="center", va="center", fontsize=8.5, color="#333")
    ax.text(x + 1.1, 0.7, f, ha="center", va="center", fontsize=8.5, family="monospace", color="#1f6f55")
    ax.annotate("", (x + 1.1, 1.05), (x + 1.1, 1.2), arrowprops=dict(arrowstyle="-", color="#999", lw=1))
    if i < 3:
        ax.annotate("", (x + 2.65, 1.9), (x + 2.25, 1.9), arrowprops=dict(arrowstyle="->", color="#13497a", lw=1.8))
ax.text(5.5, 3.0, "Sales pipeline: raw CSV -> clean CSV -> SQL -> charts", ha="center", fontsize=12, weight="bold")
fig.savefig(OUT, dpi=150, bbox_inches="tight", facecolor="white")
