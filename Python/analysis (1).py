"""
analysis.py
-----------
Pandas version of the movie analysis (same numbers as the SQL queries) and
the three dashboards from the presentation, drawn with matplotlib.

Reads : data/movies.csv, data/reviews.csv, data/yearly_trends.csv
Writes: outputs/movie_kpis.csv          profit, ROI and verdict per film
        outputs/genre_summary.csv       one row per genre
        outputs/budget_band_roi.csv     ROI by budget band
        dashboards/dashboard1_box_office_overview.png
        dashboards/dashboard2_audience_ratings.png
        dashboards/dashboard3_profitability.png

Run:  python src/analysis.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                     # draw to files, no window needed
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT, DASH = ROOT / "data", ROOT / "outputs", ROOT / "dashboards"

RED, GOLD, INK, MUTE = "#b3202a", "#a86f0f", "#1e2533", "#5b6474"
BG, PANEL, LINE = "#f4f5f8", "#ffffff", "#d3d8e0"


# ---------------------------------------------------------------- data
def load():
    movies = pd.read_csv(DATA / "movies.csv")
    reviews = pd.read_csv(DATA / "reviews.csv")
    yearly = pd.read_csv(DATA / "yearly_trends.csv")
    return movies, reviews, yearly


def money(x):
    """Round half up (9728.5 -> 9,729) like Excel and the presentation do."""
    return f"{int(x + 0.5):,}"


def verdict(roi):
    if roi >= 5:
        return "Blockbuster"
    if roi >= 1:
        return "Hit"
    return "Loss"


def add_kpis(movies):
    """Add profit, roi and verdict columns (the KPIs from the presentation)."""
    df = movies.copy()
    df["profit"] = df["revenue"] - df["budget"]
    # Python's round() (not numpy's) so the result matches SQL's ROUND()
    df["roi"] = [round(r / b, 1) for r, b in zip(df["revenue"], df["budget"])]
    df["verdict"] = df["roi"].apply(verdict)
    return df


def genre_summary(df):
    g = df.groupby("genre").agg(
        films=("movie_id", "count"),
        total_budget=("budget", "sum"),
        total_revenue=("revenue", "sum"),
        avg_rating=("rating", "mean"),
        total_votes=("votes", "sum"),
    )
    g["total_profit"] = g["total_revenue"] - g["total_budget"]
    g["roi"] = [round(r / b, 1) for r, b in zip(g["total_revenue"], g["total_budget"])]
    g["avg_rating"] = g["avg_rating"].round(2)
    return g.sort_values("roi", ascending=False).reset_index()


def budget_bands(df):
    """ROI for low, mid and high budget films (same bands as SQL query Q14)."""
    band = pd.cut(df["budget"], bins=[0, 50, 170, 10_000], right=False,
                  labels=["Low (under 50)", "Mid (50 to 169)", "High (170 and above)"])
    b = (df.assign(budget_band=band)
           .groupby("budget_band", observed=True)
           .agg(films=("movie_id", "count"),
                band_budget=("budget", "sum"),
                band_revenue=("revenue", "sum"))
           .reset_index())
    b["roi"] = [round(r / x, 1) for r, x in zip(b["band_revenue"], b["band_budget"])]
    return b[["budget_band", "films", "roi"]]


# ---------------------------------------------------------- drawing helpers
def tile(fig, x, label, value, w=0.21):
    """A KPI tile: white rounded box, small label, big gold number."""
    ax = fig.add_axes([x, 0.80, w, 0.11])
    ax.set_axis_off()
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.08",
                                fc=PANEL, ec=LINE, transform=ax.transAxes))
    ax.text(0.06, 0.68, label, color=MUTE, fontsize=10, transform=ax.transAxes)
    ax.text(0.06, 0.18, value, color=GOLD, fontsize=20, fontweight="bold",
            transform=ax.transAxes)


def panel(fig, rect, title):
    ax = fig.add_axes(rect)
    ax.set_facecolor(PANEL)
    ax.set_title(title, loc="left", color=INK, fontsize=11, fontweight="bold")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(LINE)
    ax.tick_params(colors=MUTE, labelsize=9)
    return ax


def start(title, subtitle):
    fig = plt.figure(figsize=(12, 6.75), facecolor=BG)
    fig.text(0.03, 0.955, title, color=INK, fontsize=17, fontweight="bold")
    fig.text(0.03, 0.925, subtitle, color=GOLD, fontsize=10)
    return fig


def label_bars(ax, bars, fmt="{:,.0f}"):
    for b in bars:
        w = b.get_width()
        ax.text(w, b.get_y() + b.get_height() / 2, " " + fmt.format(w),
                va="center", color=INK, fontsize=9)


def hbar(ax, names, values, color=RED, fmt="{:,.0f}"):
    bars = ax.barh(names, values, color=color)
    ax.invert_yaxis()
    ax.set_xlim(0, max(values) * 1.18)
    label_bars(ax, bars, fmt)


# ---------------------------------------------------------------- dashboards
def dashboard1(df, g, yearly):
    fig = start("IBM Bob  |  Movie Scope: Box Office Overview", "Dashboard 1 of 3")
    tile(fig, 0.03, "Films", f"{len(df)}")
    tile(fig, 0.27, "Revenue ($M)", money(df['revenue'].sum()))
    tile(fig, 0.51, "Profit ($M)", money(df['profit'].sum()))
    tile(fig, 0.75, "Avg rating", f"{df['rating'].mean():.1f}")

    by_rev = g.sort_values("total_revenue", ascending=False)
    ax = panel(fig, [0.13, 0.10, 0.34, 0.60], "Revenue by genre ($M)")
    hbar(ax, by_rev["genre"], by_rev["total_revenue"])

    ax = panel(fig, [0.57, 0.10, 0.39, 0.60], "Global box office trend ($B)")
    ax.plot(yearly["year"], yearly["box_office_usd_b"], color=GOLD, marker="o", lw=2.2)
    ax.set_xticks(yearly["year"])
    ax.set_xticklabels([str(y)[2:] for y in yearly["year"]])
    ax.grid(axis="y", color=LINE, lw=0.6)
    fig.savefig(DASH / "dashboard1_box_office_overview.png", dpi=130)
    plt.close(fig)


def dashboard2(df, g):
    fig = start("IBM Bob  |  Movie Scope: Audience and Ratings", "Dashboard 2 of 3")
    top = df.sort_values(["rating", "votes"], ascending=False).head(5)
    ax = panel(fig, [0.17, 0.12, 0.31, 0.72], "Top 5 rated films")
    hbar(ax, top["movie_name"], top["rating"], fmt="{:.1f}")
    ax.set_xlim(0, 10.5)

    votes = g.sort_values("total_votes", ascending=False)
    ax = panel(fig, [0.62, 0.12, 0.34, 0.72], "Votes by genre (thousands)")
    hbar(ax, votes["genre"], votes["total_votes"], color=GOLD)
    fig.savefig(DASH / "dashboard2_audience_ratings.png", dpi=130)
    plt.close(fig)


def dashboard3(df, g):
    fig = start("IBM Bob  |  Movie Scope: Profit and ROI", "Dashboard 3 of 3")
    best = g.iloc[0]
    star = df.sort_values("profit", ascending=False).iloc[0]
    tile(fig, 0.03, "Best genre ROI", f"{best['roi']}x ({best['genre']})", w=0.30)
    tile(fig, 0.37, "Top earner", star["movie_name"], w=0.27)
    tile(fig, 0.68, "Total budget ($M)", money(df['budget'].sum()), w=0.29)

    ax = panel(fig, [0.12, 0.10, 0.35, 0.60], "ROI by genre (revenue per $1 budget)")
    hbar(ax, g["genre"], g["roi"], fmt="{:.1f}x")

    top5 = df.sort_values("profit", ascending=False).head(5)
    ax = panel(fig, [0.62, 0.10, 0.34, 0.60], "Top 5 films by profit ($M)")
    hbar(ax, top5["movie_name"], top5["profit"], color=GOLD)
    fig.savefig(DASH / "dashboard3_profitability.png", dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------- main
def main():
    OUT.mkdir(exist_ok=True)
    DASH.mkdir(exist_ok=True)
    movies, reviews, yearly = load()
    df = add_kpis(movies)
    g = genre_summary(df)
    bands = budget_bands(df)

    df.to_csv(OUT / "movie_kpis.csv", index=False)
    g.to_csv(OUT / "genre_summary.csv", index=False)
    bands.to_csv(OUT / "budget_band_roi.csv", index=False)

    print("HEADLINE KPIs")
    print(f"  Films            {len(df)}")
    print(f"  Revenue ($M)     {df['revenue'].sum():,.0f}")
    print(f"  Budget ($M)      {df['budget'].sum():,.1f}")
    print(f"  Profit ($M)      {df['profit'].sum():,.1f}  (shown as {money(df['profit'].sum())} on the dashboard)")
    print(f"  Avg rating       {df['rating'].mean():.1f}")
    hits = (df["roi"] >= 1).mean() * 100
    blockbusters = (df["roi"] >= 5).mean() * 100
    print(f"  Success rate     {hits:.0f}% earned back their budget, "
          f"{blockbusters:.0f}% earned 5x or more")

    print("\nGENRE SUMMARY (best ROI first)")
    print(g.to_string(index=False))

    print("\nPROFIT, ROI AND VERDICT")
    print(df[["movie_name", "profit", "roi", "verdict"]]
          .sort_values("profit", ascending=False).to_string(index=False))

    print("\nROI BY BUDGET BAND")
    print(bands.to_string(index=False))

    print("\nCORRELATIONS")
    print(f"  budget vs revenue : {df['budget'].corr(df['revenue']):.2f}")
    print(f"  budget vs ROI     : {df['budget'].corr(df['roi']):.2f}")
    print(f"  rating vs votes   : {df['rating'].corr(df['votes']):.2f}")

    dashboard1(df, g, yearly)
    dashboard2(df, g)
    dashboard3(df, g)
    print(f"\nSaved 3 dashboard images to {DASH}")


if __name__ == "__main__":
    main()
