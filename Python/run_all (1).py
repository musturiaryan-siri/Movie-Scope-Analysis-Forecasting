"""
run_all.py
----------
Runs the whole project in order with one command:

    python src/run_all.py

  1. generate_data.py  -> data/*.csv
  2. run_sql.py        -> outputs/movie_scope.db, outputs/sql_results.txt
  3. analysis.py       -> KPI tables + the 3 dashboard images
  4. forecast.py       -> outputs/forecast_trend.csv / .png
  5. predictive.py     -> outputs/predictive_loo.csv
  6. build_html.py     -> dashboards/movie_scope_dashboard.html

Needs:  pip install -r requirements.txt
"""
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
STEPS = [
    ("Generate the dataset", "generate_data.py"),
    ("Build the SQL database and run the queries", "run_sql.py"),
    ("Analysis and dashboard images", "analysis.py"),
    ("Box office forecast", "forecast.py"),
    ("Predictive model", "predictive.py"),
    ("HTML dashboard", "build_html.py"),
]


def main():
    for number, (title, script) in enumerate(STEPS, start=1):
        print(f"\n{'=' * 64}\nStep {number} of {len(STEPS)}: {title}  ({script})\n{'=' * 64}")
        result = subprocess.run([sys.executable, str(SRC / script)])
        if result.returncode != 0:
            print(f"\nStopped: {script} failed (exit code {result.returncode}).")
            sys.exit(result.returncode)
    print("\nAll done. Open dashboards/movie_scope_dashboard.html in your browser.")


if __name__ == "__main__":
    main()
