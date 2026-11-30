"""
predictive.py
-------------
"Predicting Future Movie Success": features in, revenue and a Hit / Blockbuster
verdict out (slide 52 of the presentation).

Features : budget, rating, votes (thousands)
Models   : Linear Regression and Random Forest (scikit-learn)
Testing  : leave-one-out, each film is predicted by a model that never saw it,
           which is the right test when there are only 10 films.

IMPORTANT: ten films is far too small for a trustworthy model. This script
shows the method end to end; the numbers it prints are for learning. With a
bigger dataset (for example thousands of TMDB films) the same code applies.

Run:   python src/predictive.py
Try a new film:
       python src/predictive.py --budget 80 --rating 8.0 --votes 1000
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import LeaveOneOut, cross_val_predict

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / "data", ROOT / "outputs"
FEATURES = ["budget", "rating", "votes"]


def verdict(roi):
    return "Blockbuster" if roi >= 5 else "Hit" if roi >= 1 else "Loss"


def models():
    return {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=200, random_state=42),
    }


def main():
    parser = argparse.ArgumentParser(description="Predict revenue for a new film")
    parser.add_argument("--budget", type=float, help="budget in US$ millions")
    parser.add_argument("--rating", type=float, help="expected audience rating 0-10")
    parser.add_argument("--votes", type=float, help="expected votes in thousands")
    args = parser.parse_args()

    OUT.mkdir(exist_ok=True)
    df = pd.read_csv(DATA / "movies.csv")
    X, y = df[FEATURES], df["revenue"]

    # ---- leave-one-out test -------------------------------------------
    print("LEAVE-ONE-OUT TEST (each film predicted without seeing itself)")
    table = pd.DataFrame({"movie_name": df["movie_name"], "actual_revenue": y})
    scores = []
    for name, model in models().items():
        pred = cross_val_predict(model, X, y, cv=LeaveOneOut())
        table[name] = pred.round(0)
        mae = np.mean(np.abs(pred - y))
        ss_res = np.sum((y - pred) ** 2)
        ss_tot = np.sum((y - y.mean()) ** 2)
        scores.append((name, mae, 1 - ss_res / ss_tot))
    print(table.to_string(index=False))
    print()
    for name, mae, r2 in scores:
        print(f"  {name:<18} average error ${mae:,.0f}M   R2 {r2:.2f}")
    print("  (R2 below 0 means worse than simply guessing the average revenue.)")
    table.to_csv(OUT / "predictive_loo.csv", index=False)

    # ---- predict a new film -------------------------------------------
    if args.budget is None:
        print("\nTip: add --budget 80 --rating 8.0 --votes 1000 to predict a new film.")
        return
    if args.rating is None or args.votes is None:
        parser.error("give --budget, --rating and --votes together")
    new = pd.DataFrame([[args.budget, args.rating, args.votes]], columns=FEATURES)
    print(f"\nNEW FILM: budget ${args.budget:g}M, rating {args.rating:g}, "
          f"votes {args.votes:g}K")
    for name, model in models().items():
        model.fit(X, y)
        revenue = float(model.predict(new)[0])
        roi = revenue / args.budget
        print(f"  {name:<18} revenue ${revenue:,.0f}M   ROI {roi:.1f}x   -> {verdict(roi)}")
    print("Predictions guide, they never replace judgement (and 10 films is a tiny sample).")


if __name__ == "__main__":
    main()
