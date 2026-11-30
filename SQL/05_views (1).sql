-- =====================================================================
-- 05_views.sql  |  Views
-- Movie Scope Analysis
-- A view is a saved query. These views feed the dashboards, so every
-- dashboard number comes from one place.
-- =====================================================================

DROP VIEW IF EXISTS v_movie_profit;
DROP VIEW IF EXISTS v_genre_summary;
DROP VIEW IF EXISTS v_top_rated;
DROP VIEW IF EXISTS v_genre_reviews;
DROP VIEW IF EXISTS v_yearly_trends;
DROP VIEW IF EXISTS v_kpi_summary;

-- Profit, ROI and verdict for each film
CREATE VIEW v_movie_profit AS
SELECT movie_id,
       movie_name,
       genre,
       budget,
       revenue,
       revenue - budget                            AS profit,
       ROUND(revenue * 1.0 / budget, 1)            AS roi,
       CASE
         WHEN revenue * 1.0 / budget >= 5 THEN 'Blockbuster'
         WHEN revenue * 1.0 / budget >= 1 THEN 'Hit'
         ELSE 'Loss'
       END                                         AS verdict
FROM movies;

-- One row per genre: films, money, ROI, rating, votes
CREATE VIEW v_genre_summary AS
SELECT genre,
       COUNT(*)                                    AS films,
       SUM(budget)                                 AS total_budget,
       SUM(revenue)                                AS total_revenue,
       SUM(revenue - budget)                       AS total_profit,
       ROUND(SUM(revenue) * 1.0 / SUM(budget), 1)  AS roi,
       ROUND(AVG(rating), 2)                       AS avg_rating,
       SUM(votes)                                  AS total_votes
FROM movies
GROUP BY genre;

-- Five best-rated films that have more than 500K votes
CREATE VIEW v_top_rated AS
SELECT movie_name, rating, votes
FROM movies
WHERE votes > 500
ORDER BY rating DESC, votes DESC
LIMIT 5;

-- Audience reviews and average stars per genre
CREATE VIEW v_genre_reviews AS
SELECT m.genre,
       COUNT(r.review_id)                          AS reviews,
       ROUND(AVG(r.stars), 1)                      AS avg_stars
FROM movies m
JOIN reviews r ON m.movie_id = r.movie_id
GROUP BY m.genre;

-- Yearly trend with the change from the previous year (window function)
CREATE VIEW v_yearly_trends AS
SELECT year,
       releases,
       box_office_usd_b,
       ROUND(box_office_usd_b - LAG(box_office_usd_b) OVER (ORDER BY year), 1)
                                                   AS change_vs_prev_year
FROM yearly_trends;

-- Headline KPI tiles for Dashboard 1 and 3
CREATE VIEW v_kpi_summary AS
SELECT COUNT(*)                                    AS films,
       SUM(revenue)                                AS total_revenue,
       SUM(budget)                                 AS total_budget,
       SUM(revenue - budget)                       AS total_profit,
       ROUND(AVG(rating), 1)                       AS avg_rating
FROM movies;

-- ---- Using the views -------------------------------------------------

-- V1: KPI tiles
SELECT * FROM v_kpi_summary;

-- V2: Genre summary, best ROI first
SELECT * FROM v_genre_summary ORDER BY roi DESC;

-- V3: Five most profitable films
SELECT movie_name, genre, profit, roi, verdict
FROM v_movie_profit
ORDER BY profit DESC
LIMIT 5;

-- V4: Yearly box office with change from the previous year
SELECT * FROM v_yearly_trends ORDER BY year;
