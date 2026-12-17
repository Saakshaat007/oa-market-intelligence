# ruff: noqa: E501  (chart titles and labels are long strings)
"""Builds the README charts (light and dark variants) from the published warehouse.

Run from the repository root:  python scripts/make_readme_charts.py
"""

import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path.cwd()
DB = ROOT / "data/published/warehouse.db"
OUT = ROOT / "docs/images"

THEMES = {
    "light": dict(
        bg="#ffffff",
        text="#191919",
        muted="#666666",
        grid="#e6e6e6",
        s1="#257de0",
        s2="#f47230",
        band1="#b6d5f8",
        band2="#dbeafd",
        gray="#c4c4c4",
    ),
    "dark": dict(
        bg="#0d1117",
        text="#e6edf3",
        muted="#9198a1",
        grid="#262c36",
        s1="#338ced",
        s2="#e76624",
        band1="#1b4a85",
        band2="#14335c",
        gray="#4a515b",
    ),
}

plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 12})


def style(ax, t, ygrid=True):
    ax.set_facecolor(t["bg"])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(t["grid"])
    ax.tick_params(colors=t["muted"], length=0, labelsize=11)
    if ygrid:
        ax.yaxis.grid(True, color=t["grid"], linewidth=0.8)
        ax.set_axisbelow(True)


def title(fig, t, head, sub):
    fig.text(0.035, 0.94, head, fontsize=19, fontweight="bold", color=t["text"], va="top")
    fig.text(0.035, 0.865, sub, fontsize=12.5, color=t["muted"], va="top")


def save(fig, name, mode):
    fig.savefig(OUT / f"{name}_{mode}.png", dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)


con = sqlite3.connect(DB)
monthly = pd.read_sql(
    "SELECT month_id, visit_share FROM gold_visit_share_monthly ORDER BY month_id", con
)
monthly["date"] = pd.to_datetime(monthly.month_id.astype(str), format="%Y%m")
monthly["pct"] = monthly.visit_share * 100
fc = pd.read_sql(
    "SELECT target_month_id, point_share, lo80_share, hi80_share, lo90_share, hi90_share "
    "FROM pred_batch WHERE level='national' ORDER BY horizon",
    con,
)
fc["date"] = pd.to_datetime(fc.target_month_id.astype(str), format="%Y%m")
scores = pd.read_sql(
    "SELECT horizon, method, score, serving FROM model_scores WHERE task='T1' AND scenario='main'",
    con,
)
spec = pd.read_sql(
    "SELECT s.specialty_name AS specialty, SUM(f.patient_visits) AS visits FROM fact_product_visits f "
    "JOIN dim_product p USING(product_id) JOIN dim_specialty s USING(specialty_id) "
    "WHERE p.treatment_category='branded_injectable' GROUP BY 1 ORDER BY 2 DESC",
    con,
)
yearly = pd.read_sql(
    "SELECT month_id/100 AS year, SUM(branded_injectable_visits) AS visits, COUNT(*) AS n "
    "FROM gold_visit_share_monthly GROUP BY 1",
    con,
)
con.close()
rev = pd.read_csv(ROOT / "data/reference/company_revenue.csv")
rev = rev[rev.period_type == "year"].assign(year=lambda d: d.fiscal_label.str[2:].astype(int))

for mode, t in THEMES.items():
    # 1. National share with the forecast and its ranges
    fig, ax = plt.subplots(figsize=(12, 5.6), facecolor=t["bg"])
    fig.subplots_adjust(left=0.07, right=0.83, top=0.78, bottom=0.1)
    style(ax, t)
    last = monthly.iloc[-1]
    fx = pd.concat(
        [
            pd.DataFrame(
                {
                    "date": [last.date],
                    "lo90_share": [last.visit_share],
                    "hi90_share": [last.visit_share],
                    "lo80_share": [last.visit_share],
                    "hi80_share": [last.visit_share],
                    "point_share": [last.visit_share],
                }
            ),
            fc,
        ]
    )
    ax.fill_between(
        fx.date, fx.lo90_share * 100, fx.hi90_share * 100, color=t["band2"], lw=0, label="90% range"
    )
    ax.fill_between(
        fx.date, fx.lo80_share * 100, fx.hi80_share * 100, color=t["band1"], lw=0, label="80% range"
    )
    ax.plot(monthly.date, monthly.pct, color=t["s1"], lw=2, solid_capstyle="round")
    ax.plot(fx.date, fx.point_share * 100, color=t["s1"], lw=2, ls=(0, (4, 3)))
    ax.scatter(
        fc.date, fc.point_share * 100, s=38, color=t["s1"], zorder=3, edgecolor=t["bg"], linewidth=2
    )
    peak = monthly.loc[monthly.pct.idxmax()]
    ax.scatter(
        [peak.date], [peak.pct], s=46, color=t["s1"], zorder=3, edgecolor=t["bg"], linewidth=2
    )
    ax.annotate(
        f"Peak {peak.pct:.2f}%\nDec 2021",
        (peak.date, peak.pct),
        xytext=(14, -4),
        textcoords="offset points",
        color=t["text"],
        fontsize=11,
        va="center",
    )
    ax.annotate(
        f"Sep 2026\n{last.pct:.2f}%",
        (last.date, last.pct),
        xytext=(-14, -52),
        textcoords="offset points",
        color=t["text"],
        fontsize=11,
        ha="right",
    )
    end = fc.iloc[-1]
    ax.text(
        end.date + pd.Timedelta(days=25),
        end.point_share * 100,
        "Forecast\n1.89% for Oct 2026,\nDec 2026, Mar 2027",
        color=t["text"],
        fontsize=11,
        va="center",
    )
    ax.text(
        end.date + pd.Timedelta(days=25),
        end.lo90_share * 100 - 0.03,
        "90% range\n1.38% to 2.18%",
        color=t["muted"],
        fontsize=10.5,
        va="top",
    )
    ax.set_ylim(1.2, 3.6)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.1f}%"))
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(monthly.date.min() - pd.Timedelta(days=20), fc.date.max() + pd.Timedelta(days=15))
    title(
        fig,
        t,
        "Zilretta's share of osteoarthritis visits, with the forecast",
        "Monthly share of visits (Zilretta / Zilretta + generic steroid injections + NSAID/OTC), Oct 2020 to Sep 2026",
    )
    save(fig, "share_forecast", mode)

    # 2. National forecast error: no model beats "same as last month"
    names = {
        "last_month": "Same as last month",
        "ets_damped": "Exponential smoothing (damped)",
        "ets_seasonal": "Exponential smoothing (seasonal)",
        "ridge": "Ridge regression",
        "same_month_last_year": "Same month last year",
    }
    order = list(names)
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.8), facecolor=t["bg"], sharey=True)
    fig.subplots_adjust(left=0.22, right=0.97, top=0.7, bottom=0.12, wspace=0.12)
    for ax, h in zip(axes, (1, 3, 6), strict=True):
        style(ax, t, ygrid=False)
        ax.xaxis.grid(True, color=t["grid"], linewidth=0.8)
        ax.set_axisbelow(True)
        d = scores[scores.horizon == h].set_index("method").reindex(order)
        colors = [t["s1"] if m == "last_month" else t["gray"] for m in order]
        ax.barh(range(len(order)), d.score, color=colors, height=0.55)
        for i, v in enumerate(d.score):
            ax.text(
                v + 0.006,
                i,
                f"{v:.3f}",
                va="center",
                fontsize=10.5,
                color=t["text"] if order[i] == "last_month" else t["muted"],
            )
        ax.set_title(
            f"{h} month{'s' if h > 1 else ''} ahead", color=t["text"], fontsize=12.5, loc="left"
        )
        ax.set_xlim(0, 0.42)
        ax.invert_yaxis()
        ax.spines["bottom"].set_visible(False)
    axes[0].set_yticks(range(len(order)), [names[m] for m in order], color=t["text"])
    title(
        fig,
        t,
        'No trained model reliably beats "same as last month"',
        "Mean absolute error, percentage points (lower is better), walk-forward tests. Smaller gaps, such as damped\nsmoothing at 1 month, did not pass the pre-registered significance test, so the simple rule serves",
    )
    save(fig, "national_scoreboard", mode)

    # 3. Company sales against IQVIA visits, both indexed to 2021
    v = yearly[(yearly.n == 12) & yearly.year.between(2021, 2025)].set_index("year").visits
    s = rev.set_index("year").net_sales_usd.loc[2021:2025]
    vi, si = v / v.loc[2021] * 100, s / s.loc[2021] * 100
    fig, ax = plt.subplots(figsize=(12, 5.2), facecolor=t["bg"])
    fig.subplots_adjust(left=0.07, right=0.82, top=0.76, bottom=0.1)
    style(ax, t)
    ax.axhline(100, color=t["muted"], lw=0.8)
    ax.plot(si.index, si.values, color=t["s2"], lw=2, marker="o", ms=7, mec=t["bg"], mew=2)
    ax.plot(vi.index, vi.values, color=t["s1"], lw=2, marker="o", ms=7, mec=t["bg"], mew=2)
    ax.text(
        2025.08,
        si.iloc[-1],
        f"Company net sales\n{si.iloc[-1]:.0f}",
        color=t["text"],
        va="center",
        fontsize=11.5,
    )
    ax.text(
        2025.08,
        vi.iloc[-1],
        f"IQVIA Zilretta visits\n{vi.iloc[-1]:.0f}",
        color=t["text"],
        va="center",
        fontsize=11.5,
    )
    ax.set_xticks(range(2021, 2026))
    ax.set_xlim(2020.8, 2025.05)
    ax.set_ylim(40, 130)
    title(
        fig,
        t,
        "Sales kept rising while recorded visits fell",
        "Both indexed to 2021 = 100. The gap is why the size of the decline is never quoted as a market fact",
    )
    save(fig, "sales_vs_visits", mode)

    # 4. Where Zilretta visits come from
    top = spec.head(8).copy()
    top.loc[len(top)] = ["All other specialties", spec.visits.iloc[8:].sum()]
    top["pct"] = top.visits / spec.visits.sum() * 100
    fig, ax = plt.subplots(figsize=(12, 5.2), facecolor=t["bg"])
    fig.subplots_adjust(left=0.26, right=0.95, top=0.76, bottom=0.06)
    style(ax, t, ygrid=False)
    ax.spines["bottom"].set_visible(False)
    ax.set_xticks([])
    colors = [t["s1"]] * 2 + [t["gray"]] * (len(top) - 2)
    ax.barh(range(len(top)), top.pct, color=colors, height=0.6)
    for i, (p, n) in enumerate(zip(top.pct, top.visits, strict=True)):
        ax.text(
            p + 0.4,
            i,
            f"{p:.0f}%  ({n:,.0f} visits)",
            va="center",
            fontsize=10.5,
            color=t["text"] if i < 2 else t["muted"],
        )
    ax.set_yticks(
        range(len(top)), [x.title().replace("&", "and") for x in top.specialty], color=t["text"]
    )
    ax.invert_yaxis()
    ax.set_xlim(0, 45)
    title(
        fig,
        t,
        "Two specialties account for two thirds of Zilretta visits",
        "Share of all Zilretta visits by prescriber specialty, Oct 2020 to Sep 2026",
    )
    save(fig, "specialty_mix", mode)

print("written to", OUT)
