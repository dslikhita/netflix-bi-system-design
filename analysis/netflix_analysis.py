"""
netflix_analysis.py
Cleans the Kaggle Netflix regional data, loads it into SQLite, runs the KPI
queries in kpi_queries.sql and saves the charts used in the README.

Run from the repository root:  python analysis/netflix_analysis.py
Needs: pandas, matplotlib (sqlite3 is built into Python)
"""

import re
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

RAW = Path("data/raw/netflix_revenue_subscribers_by_region_raw.csv")
CLEAN = Path("data/clean/netflix_regional_quarterly.csv")
SQL = Path("analysis/kpi_queries.sql")
IMAGES = Path("images")

REGION_NAMES = {  # standardise names (data mapping rule)
    "United States and Canada": "US and Canada",
    "Europe, Middle East and Africa": "EMEA",
    "Latin America": "Latin America",
    "Asia-Pacific": "Asia-Pacific",
}
COLOURS = {"US and Canada": "#1F3A5F", "EMEA": "#3E7CB1",
           "Latin America": "#E07A3F", "Asia-Pacific": "#C0392B"}


# ---- 1. Clean ------------------------------------------------------------------
def clean_data() -> pd.DataFrame:
    raw = pd.read_csv(RAW)
    # Keep only the four source columns and the rows that hold real data.
    # (The raw export also holds blank rows and a side table of simulated values.)
    df = raw[["Area", "Years", "Revenue", "Subscribers"]].dropna(subset=["Area", "Years"]).copy()

    df["Region"] = df["Area"].str.replace(r"\s+", " ", regex=True).str.strip().map(REGION_NAMES)
    parts = df["Years"].str.extract(r"Q(?P<Quarter>[1-4])\s*-\s*(?P<Year>\d{4})")
    df["Year"] = parts["Year"].astype(int)
    df["Quarter"] = parts["Quarter"].astype(int)
    df["Period"] = df["Year"].astype(str) + " Q" + df["Quarter"].astype(str)
    df["Quarter_Index"] = (df["Year"] - 2018) * 4 + df["Quarter"]
    df["Revenue_USD"] = df["Revenue"].astype("int64")
    df["Paid_Members"] = df["Subscribers"].astype("int64")
    df["Revenue_per_Member"] = (df["Revenue_USD"] / df["Paid_Members"]).round(2)

    first = df.loc[df["Quarter_Index"] == df["Quarter_Index"].min()].set_index("Region")["Paid_Members"]
    df["Growth_vs_Q1_2018_Pct"] = (100 * (df["Paid_Members"] / df["Region"].map(first) - 1)).round(1)

    df = df[["Region", "Year", "Quarter", "Period", "Quarter_Index",
             "Revenue_USD", "Paid_Members", "Revenue_per_Member", "Growth_vs_Q1_2018_Pct"]]
    df = df.sort_values(["Quarter_Index", "Region"]).reset_index(drop=True)

    # Validation (implementation requirement 1: no blanks, all 4 regions every quarter)
    assert df["Region"].notna().all(), "Unmapped region name"
    assert df.notna().all().all(), "Blank values found"
    assert (df.groupby("Quarter_Index")["Region"].nunique() == 4).all(), "A quarter is missing a region"
    assert not df.duplicated(["Region", "Quarter_Index"]).any(), "Duplicate region-quarter rows"

    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False)
    print(f"Clean data: {len(df)} rows, {df['Period'].iloc[0]} to {df['Period'].iloc[-1]}, "
          f"{df['Region'].nunique()} regions -> {CLEAN}")
    return df


# ---- 2. KPIs in SQL ------------------------------------------------------------------
def run_sql(df: pd.DataFrame) -> dict:
    con = sqlite3.connect(":memory:")
    df.to_sql("netflix_regional", con, index=False)
    results = {}
    for block in re.split(r"\n(?=-- name: )", SQL.read_text()):
        m = re.search(r"-- name: (\w+)", block)
        if not m:
            continue
        query = block.split("\n", 1)[1].strip()
        results[m.group(1)] = pd.read_sql_query(query, con)
    con.close()
    for name, res in results.items():
        print(f"\n== {name}")
        print(res.to_string(index=False) if len(res) else "(no rows: all checks passed)")
    return results


# ---- 3. Charts ------------------------------------------------------------------
def style(ax, title, subtitle=None):
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", pad=24 if subtitle else 10)
    if subtitle:
        ax.text(0, 1.02, subtitle, transform=ax.transAxes, fontsize=10, color="#555555")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors="#333333")


def make_charts(df: pd.DataFrame, results: dict) -> None:
    IMAGES.mkdir(exist_ok=True)
    source = "Source: Netflix quarterly revenue and paid memberships by region, Q1 2018 to Q2 2020 (public data via Kaggle)"

    # Growth by region
    g = results["growth_by_region"].sort_values("Member_Growth_Pct")
    fig, ax = plt.subplots(figsize=(9, 4.2))
    bars = ax.barh(g["Region"], g["Member_Growth_Pct"], color=[COLOURS[r] for r in g["Region"]])
    ax.bar_label(bars, labels=[f"+{v:.0f}%" for v in g["Member_Growth_Pct"]], padding=4, fontsize=11)
    ax.set_xlim(0, g["Member_Growth_Pct"].max() * 1.15)
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    style(ax, "Asia-Pacific paid memberships tripled; US and Canada grew 20%",
          "Paid-membership growth, Q1 2018 to Q2 2020")
    fig.text(0.01, 0.01, source, fontsize=8, color="#777777")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(IMAGES / "member_growth_by_region.png", dpi=150)
    plt.close(fig)

    # Paid members over time
    fig, ax = plt.subplots(figsize=(9, 4.5))
    periods = df.drop_duplicates("Quarter_Index")["Period"].tolist()
    for region, d in df.groupby("Region"):
        ax.plot(d["Quarter_Index"], d["Paid_Members"] / 1e6, marker="o", ms=4, lw=2, color=COLOURS[region])
        ax.annotate(region, (d["Quarter_Index"].iloc[-1], d["Paid_Members"].iloc[-1] / 1e6),
                    xytext=(6, 0), textcoords="offset points", va="center", fontsize=10, color=COLOURS[region])
    ax.set_xticks(range(1, len(periods) + 1), [p.replace(" ", "\n") for p in periods], fontsize=9)
    ax.set_ylabel("Paid members (millions)")
    ax.set_ylim(0, None)
    ax.set_xlim(0.7, len(periods) + 1.8)
    ax.grid(axis="y", color="#E5E5E5")
    style(ax, "Paid members at each quarter end, by region",
          "Point-in-time counts: each quarter shows the members at that date")
    fig.text(0.01, 0.01, source, fontsize=8, color="#777777")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(IMAGES / "paid_members_by_quarter.png", dpi=150)
    plt.close(fig)

    # Revenue per member over time
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for region, d in df.groupby("Region"):
        ax.plot(d["Quarter_Index"], d["Revenue_per_Member"], marker="o", ms=4, lw=2, color=COLOURS[region])
        ax.annotate(f"{region} ${d['Revenue_per_Member'].iloc[-1]:.2f}",
                    (d["Quarter_Index"].iloc[-1], d["Revenue_per_Member"].iloc[-1]),
                    xytext=(6, 0), textcoords="offset points", va="center", fontsize=10, color=COLOURS[region])
    ax.set_xticks(range(1, len(periods) + 1), [p.replace(" ", "\n") for p in periods], fontsize=9)
    ax.set_ylabel("Quarterly revenue per member (USD)")
    ax.set_ylim(0, None)
    ax.set_xlim(0.7, len(periods) + 3.2)
    ax.grid(axis="y", color="#E5E5E5")
    style(ax, "Latin America earns less per member than in 2018",
          "Quarterly revenue / quarter-end paid members (approximate)")
    fig.text(0.01, 0.01, source, fontsize=8, color="#777777")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(IMAGES / "revenue_per_member.png", dpi=150)
    plt.close(fig)
    print(f"\nCharts saved to {IMAGES}/")


if __name__ == "__main__":
    data = clean_data()
    kpis = run_sql(data)
    make_charts(data, kpis)
