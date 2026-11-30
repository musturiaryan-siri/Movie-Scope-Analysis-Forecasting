# Dashboards

Movie Scope Analysis has four dashboards: three drawn from the data with
Python (`src/analysis.py`, styled like the IBM Bob dashboards in the
presentation) and one interactive web dashboard (`src/build_html.py`).
All numbers come from `data/movies.csv` and `data/yearly_trends.csv`
(money in US$ millions unless stated).

Re-create all of them with `python src/run_all.py`.

---

## Dashboard 1: Box Office Overview

![Dashboard 1](dashboards/dashboard1_box_office_overview.png)

**Question it answers:** how big is the box office, and which genres bring in the money?

| KPI tile | Value |
| --- | --- |
| Films | 10 |
| Revenue ($M) | 10,920 |
| Profit ($M) | 9,729 |
| Avg rating | 8.2 |

| Chart | Type | Source |
| --- | --- | --- |
| Revenue by genre ($M) | Horizontal bars | `v_genre_summary` (SQL) |
| Global box office trend ($B) | Line, 2016 to 2025 | `v_yearly_trends` (SQL) |

Revenue by genre: Sci-Fi 4,460, Romance 2,264, Animation 1,280, Drama 1,074,
Action 1,006, Horror 574, Thriller 262.

**Insight:** Sci-Fi leads on total revenue, and the industry is still recovering
from the 2020 drop (from $11.4B in 2019 to $9.2B in 2025).

---

## Dashboard 2: Audience and Ratings

![Dashboard 2](dashboards/dashboard2_audience_ratings.png)

**Question it answers:** which films do audiences rate highest, and which genres draw the most votes?

| Top 5 rated films | Rating | Votes (K) |
| --- | --- | --- |
| The Dark Knight | 9.0 | 2,700 |
| Inception | 8.8 | 2,400 |
| Interstellar | 8.7 | 2,000 |
| Parasite | 8.5 | 900 |
| Joker | 8.4 | 1,500 |

Votes by genre (thousands): Sci-Fi 5,800, Action 2,700, Drama 1,500,
Romance 1,250, Horror 1,220, Thriller 900, Animation 640.

**Insight:** the most-voted films are also the best rated, so popularity and
quality go together in this sample.

---

## Dashboard 3: Profitability

![Dashboard 3](dashboards/dashboard3_profitability.png)

**Question it answers:** where does each dollar of budget work hardest?

| KPI tile | Value |
| --- | --- |
| Best genre ROI | 23.4x (Horror) |
| Top earner | Avatar |
| Total budget ($M) | 1,192 |

| Genre | ROI (revenue per $1 of budget) |
| --- | --- |
| Horror | 23.4x |
| Drama | 19.5x |
| Thriller | 17.5x |
| Romance | 11.3x |
| Animation | 8.5x |
| Sci-Fi | 7.9x |
| Action | 5.4x |

| Top 5 films by profit | Profit ($M) |
| --- | --- |
| Avatar | 2,686 |
| Titanic | 2,064 |
| Frozen | 1,130 |
| Joker | 1,019 |
| The Dark Knight | 821 |

**Insight:** small and mid-size genres return the most per dollar, while the
biggest earners need the biggest budgets.

---

## Dashboard 4: Interactive HTML dashboard

File: [`dashboards/movie_scope_dashboard.html`](dashboards/movie_scope_dashboard.html)
(one self-contained file, no internet or libraries needed, open it in any browser).

| Part | What it does |
| --- | --- |
| Genre filter | Dropdown that re-calculates everything on the page |
| KPI tiles | Movies, Revenue ($M), Profit ($M), Avg rating for the chosen genre |
| ROI by genre | Bars for every genre; the chosen genre is highlighted in gold |
| Top movies by revenue | Top 5 films of the chosen genre |

Built with HTML (structure), CSS (light theme with maroon and amber accents)
and JavaScript (filter and live KPI calculation). Regenerate it with
`python src/build_html.py`.

---

## Where each dashboard number comes from

| Dashboard | SQL view | Python function |
| --- | --- | --- |
| 1 Box Office Overview | `v_kpi_summary`, `v_genre_summary`, `v_yearly_trends` | `dashboard1()` in `analysis.py` |
| 2 Audience and Ratings | `v_top_rated`, `v_genre_summary` | `dashboard2()` in `analysis.py` |
| 3 Profitability | `v_movie_profit`, `v_genre_summary` | `dashboard3()` in `analysis.py` |
| 4 HTML dashboard | reads `data/movies.csv` directly | `build_html.py` |

Both routes give the same numbers, which is a good cross-check.
