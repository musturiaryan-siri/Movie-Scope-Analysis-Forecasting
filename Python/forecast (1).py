"""
forecast.py
-----------
Simple trend forecast of global box office and film releases for the next
three years (the "Predictive" level of analytics in the presentation).

Method: a straight-line (linear regression) trend fitted on the recovery
years 2022 to 2025. 2020 and 2021 are left out because the pandemic
break would distort the line.

This is a teaching example built on illustrative figures. Four data points
cannot capture real market risks, so treat the output as a rough guide.

Reads : data/yearly_trends.csv
Writes: outputs/forecast_trend.csv, outputs/forecast_trend.png

Run:  python src/forecast.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / "data", ROOT / "outputs"

FIT_FROM = 2022          # first year used to fit the trend
HORIZON = 3              # years to forecast


def fit_line(years, values):
    slope, intercept = np.polyfit(years, values, 1)
    return slope, intercept


def main():
    OUT.mkdir(exist_ok=True)
    df = pd.read_csv(DATA / "yearly_trends.csv")
    recent = df[df["year"] >= FIT_FROM]
    last_year = int(df["year"].max())
    future = np.arange(last_year + 1, last_year + 1 + HORIZON)

    rows = []
    for col, label in [("box_office_usd_b", "box_office_usd_b"), ("releases", "releases")]:
        slope, intercept = fit_line(recent["year"], recent[col])
        pred = slope * future + intercept
        print(f"{label}: trend adds {slope:+.2f} per year (fitted on {FIT_FROM}-{last_year})")
        for y, p in zip(future, pred):
            rows.append({"year": int(y), "metric": label, "forecast": round(float(p), 1)})

    out = (pd.DataFrame(rows)
             .pivot(index="year", columns="metric", values="forecast")
             .reset_index())
    out["releases"] = out["releases"].round(0).astype(int)
    out.to_csv(OUT / "forecast_trend.csv", index=False)
    print("\nFORECAST")
    print(out.to_string(index=False))

    # chart: history in gold, forecast in red dashes
    fig, ax = plt.subplots(figsize=(9, 4.6), facecolor="#f4f5f8")
    ax.set_facecolor("white")
    ax.plot(df["year"], df["box_office_usd_b"], color="#a86f0f", marker="o", lw=2.2,
            label="Actual (illustrative)")
    ax.plot([last_year, *future],
            [df["box_office_usd_b"].iloc[-1], *out["box_office_usd_b"]],
            color="#b3202a", marker="o", lw=2.2, ls="--", label="Trend forecast")
    ax.set_title("Global box office ($B): history and 3-year trend forecast",
                 loc="left", fontsize=12, fontweight="bold", color="#1e2533")
    ax.set_xticks(list(df["year"]) + list(future))
    ax.grid(axis="y", color="#d3d8e0", lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "forecast_trend.png", dpi=130)
    print(f"\nSaved {OUT / 'forecast_trend.csv'} and forecast_trend.png")


if __name__ == "__main__":
    main()
