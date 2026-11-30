"""
generate_data.py
----------------
Builds the three CSV files used by the Movie Scope Analysis project.

  data/movies.csv         10 films (the sample shown in the presentation)
  data/reviews.csv        audience star ratings (simulated, fixed seed 42)
  data/yearly_trends.csv  global releases and box office, 2016-2025 (illustrative)

NOTE ON THE DATA
  * movies.csv uses approximate budget / revenue / rating figures for ten
    well-known films. Budget and revenue are in US$ millions, votes are in
    thousands. They are good for learning and demonstration, not for
    financial reporting.
  * reviews.csv and yearly_trends.csv are illustrative. The review rows are
    simulated so that the per-genre review counts and average stars match the
    figures in the presentation (Sci-Fi 980 / 4.2, Drama 420 / 4.4,
    Thriller 310 / 4.3, Horror 540 / 3.8). The seed is fixed so every run
    produces exactly the same file.

Run:  python src/generate_data.py
"""
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SEED = 42

# movie_id, movie_name, genre, budget ($M), revenue ($M), rating, release_year, votes (K)
MOVIES = [
    (1, "Avatar", "Sci-Fi", 237, 2923, 7.9, 2009, 1400),
    (2, "Titanic", "Romance", 200, 2264, 7.9, 1997, 1250),
    (3, "Frozen", "Animation", 150, 1280, 7.4, 2013, 640),
    (4, "Joker", "Drama", 55, 1074, 8.4, 2019, 1500),
    (5, "The Dark Knight", "Action", 185, 1006, 9.0, 2008, 2700),
    (6, "Inception", "Sci-Fi", 160, 836, 8.8, 2010, 2400),
    (7, "Interstellar", "Sci-Fi", 165, 701, 8.7, 2014, 2000),
    (8, "The Conjuring", "Horror", 20, 319, 7.5, 2013, 570),
    (9, "Parasite", "Thriller", 15, 262, 8.5, 2019, 900),
    (10, "Get Out", "Horror", 4.5, 255, 7.7, 2017, 650),
]

# year, films released, global box office ($B)
YEARLY = [
    (2016, 650, 11.4), (2017, 640, 11.1), (2018, 660, 11.9), (2019, 690, 11.4),
    (2020, 260, 2.2), (2021, 370, 4.5), (2022, 520, 7.4), (2023, 600, 8.9),
    (2024, 630, 8.7), (2025, 660, 9.2),
]

# genre -> (number of reviews, average stars) taken from the presentation
REVIEW_TARGETS = {
    "Sci-Fi": (980, 4.2),
    "Drama": (420, 4.4),
    "Thriller": (310, 4.3),
    "Horror": (540, 3.8),
}
# Chance of a 1, 2, 3, 4 or 5 star review before the average is tuned
STAR_WEIGHTS = [0.03, 0.07, 0.15, 0.35, 0.40]


def write_movies():
    with open(DATA / "movies.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["movie_id", "movie_name", "genre", "budget", "revenue",
                    "rating", "release_year", "votes"])
        w.writerows(MOVIES)


def write_yearly():
    with open(DATA / "yearly_trends.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["year", "releases", "box_office_usd_b"])
        w.writerows(YEARLY)


def make_stars(rng, n, target_avg):
    """n star ratings (1-5) whose sum equals round(target_avg * n) exactly."""
    stars = rng.choices([1, 2, 3, 4, 5], weights=STAR_WEIGHTS, k=n)
    target_sum = round(target_avg * n)
    while sum(stars) != target_sum:
        i = rng.randrange(n)
        if sum(stars) < target_sum and stars[i] < 5:
            stars[i] += 1
        elif sum(stars) > target_sum and stars[i] > 1:
            stars[i] -= 1
    return stars


def write_reviews():
    rng = random.Random(SEED)
    rows, review_id = [], 1
    for genre, (n, avg) in REVIEW_TARGETS.items():
        film_ids = [m[0] for m in MOVIES if m[2] == genre]
        stars = make_stars(rng, n, avg)
        for k, s in enumerate(stars):
            rows.append((review_id, film_ids[k % len(film_ids)], s))
            review_id += 1
    with open(DATA / "reviews.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["review_id", "movie_id", "stars"])
        w.writerows(rows)
    return len(rows)


def main():
    DATA.mkdir(exist_ok=True)
    write_movies()
    write_yearly()
    n = write_reviews()
    print(f"movies.csv         {len(MOVIES)} rows")
    print(f"yearly_trends.csv  {len(YEARLY)} rows")
    print(f"reviews.csv        {n} rows")
    print(f"Files written to   {DATA}")


if __name__ == "__main__":
    main()
