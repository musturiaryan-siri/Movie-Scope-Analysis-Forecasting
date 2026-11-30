"""
run_sql.py
----------
Builds a SQLite database from the SQL files in sql/ and prints the result
of every query, so you can see the SQL part of the project working.

Order:  01_ddl.sql -> 02_dml.sql -> load reviews.csv -> 03_dql.sql
        -> 04_tcl.sql -> 05_views.sql

Output: outputs/movie_scope.db   (the database)
        outputs/sql_results.txt  (every query result as text)

Uses only the Python standard library (sqlite3).

Run:  python src/run_sql.py
"""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = ROOT / "sql"
DATA = ROOT / "data"
OUT = ROOT / "outputs"

FILES = ["01_ddl.sql", "02_dml.sql", "03_dql.sql", "04_tcl.sql", "05_views.sql"]
LOG = []


def say(text=""):
    print(text)
    LOG.append(text)


def format_table(columns, rows):
    cells = [[("" if v is None else str(v)) for v in row] for row in rows]
    widths = [len(c) for c in columns]
    for row in cells:
        for i, v in enumerate(row):
            widths[i] = max(widths[i], len(v))
    line = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    out = [line, "| " + " | ".join(c.ljust(widths[i]) for i, c in enumerate(columns)) + " |", line]
    for row in cells:
        out.append("| " + " | ".join(v.ljust(widths[i]) for i, v in enumerate(row)) + " |")
    out.append(line)
    return "\n".join(out)


def run_file(conn, path):
    """Run every statement in a .sql file; print labels and SELECT results."""
    say(f"\n=== {path.name} ===")
    labels, buf = [], ""
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not buf:
            if stripped.startswith("--"):
                text = stripped.lstrip("-").strip()
                if text[:1] in ("Q", "T", "V") and ":" in text[:4]:
                    labels.append(text)          # "Q1: ..." style label
                continue
            if not stripped:
                continue
        buf += line + "\n"
        if sqlite3.complete_statement(buf):
            cur = conn.execute(buf)
            if cur.description is not None:       # a SELECT
                rows = cur.fetchall()
                title = labels[-1] if labels else "query"
                say(f"\n{title}")
                say(format_table([d[0] for d in cur.description], rows))
            buf = ""


def load_reviews(conn):
    with open(DATA / "reviews.csv", newline="", encoding="utf-8") as f:
        rows = [(int(r["review_id"]), int(r["movie_id"]), int(r["stars"]))
                for r in csv.DictReader(f)]
    conn.executemany("INSERT INTO reviews VALUES (?, ?, ?)", rows)
    say(f"\nLoaded {len(rows)} rows from data/reviews.csv into reviews")


def main():
    OUT.mkdir(exist_ok=True)
    db_path = OUT / "movie_scope.db"
    if db_path.exists():
        db_path.unlink()
    # isolation_level=None lets the BEGIN / COMMIT / ROLLBACK in 04_tcl.sql
    # control the transactions themselves.
    conn = sqlite3.connect(db_path, isolation_level=None)
    conn.execute("PRAGMA foreign_keys = ON")
    for name in FILES:
        run_file(conn, SQL_DIR / name)
        if name == "02_dml.sql":
            load_reviews(conn)
    conn.close()
    (OUT / "sql_results.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    say(f"\nDatabase saved to {db_path}")


if __name__ == "__main__":
    main()
