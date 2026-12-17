# ruff: noqa: E501  (card text is long strings)
"""Builds the repository's social preview card (1280 x 640) from the published warehouse.

Run from the repository root:  python scripts/make_social_preview.py
Then upload docs/images/social_preview.png in the repository's Settings, Social preview.
"""

import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

ROOT = Path.cwd()
BG, TEXT, MUTED, BLUE, CHIP = "#0d1117", "#e6edf3", "#9198a1", "#338ced", "#1b2431"

con = sqlite3.connect(ROOT / "data/published/warehouse.db")
monthly = pd.read_sql(
    "SELECT month_id, visit_share FROM gold_visit_share_monthly ORDER BY month_id", con
)
fc = pd.read_sql(
    "SELECT target_month_id, point_share, lo90_share, hi90_share FROM pred_batch "
    "WHERE level='national' ORDER BY horizon",
    con,
)
con.close()

plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"]})
fig = plt.figure(figsize=(12.8, 6.4), dpi=100, facecolor=BG)

fig.text(0.06, 0.86, "OA MARKET INTELLIGENCE", color=BLUE, fontsize=17, fontweight="bold")
fig.text(
    0.06,
    0.70,
    "Forecasting a drug's share\nof doctor visits",
    color=TEXT,
    fontsize=40,
    fontweight="bold",
    va="top",
    linespacing=1.1,
)
fig.text(
    0.06, 0.43, "...and saying plainly how far to trust each forecast", color=MUTED, fontsize=19
)

chips = ["Python", "scikit-learn", "FastAPI", "AWS Lambda", "Docker", "Streamlit", "Claude API"]
renderer = fig.canvas.get_renderer()
x = 0.06
for chip in chips:
    label = fig.text(0, 0, chip, fontsize=13.5)
    text_width = label.get_window_extent(renderer).width / fig.bbox.width
    label.remove()
    width = text_width + 0.026
    fig.patches.append(
        FancyBboxPatch(
            (x, 0.235),
            width,
            0.065,
            boxstyle="round,pad=0,rounding_size=0.015",
            transform=fig.transFigure,
            facecolor=CHIP,
            edgecolor="#30363d",
        )
    )
    fig.text(x + width / 2, 0.2675, chip, color=TEXT, fontsize=13.5, ha="center", va="center")
    x += width + 0.01

stats = [
    ("9", "pipeline stages"),
    ("1,800", "tests"),
    ("122", "segments forecast"),
    ("72", "months of data"),
]
for i, (value, label) in enumerate(stats):
    fig.text(0.06 + i * 0.145, 0.12, value, color=TEXT, fontsize=26, fontweight="bold")
    fig.text(0.06 + i * 0.145, 0.075, label, color=MUTED, fontsize=12.5)

ax = fig.add_axes([0.66, 0.46, 0.3, 0.4], facecolor=BG)
series = monthly.visit_share * 100
ax.plot(range(len(series)), series, color=BLUE, lw=2.4, solid_capstyle="round")
n = len(series)
xs = [n - 1, n, n + 2, n + 5]
lo = [series.iloc[-1], *(fc.lo90_share * 100)]
hi = [series.iloc[-1], *(fc.hi90_share * 100)]
ax.fill_between(xs, lo, hi, color=BLUE, alpha=0.25, lw=0)
ax.plot(xs, [series.iloc[-1], *(fc.point_share * 100)], color=BLUE, lw=2.4, ls=(0, (3, 2.5)))
ax.set_axis_off()
fig.text(
    0.66,
    0.405,
    "Zilretta's share of OA visits, Oct 2020 to Sep 2026,\nwith the forecast and its 90% range",
    color=MUTED,
    fontsize=11.5,
    va="top",
)

out = ROOT / "docs/images/social_preview.png"
fig.savefig(out, dpi=100, facecolor=BG)
print("written to", out)
