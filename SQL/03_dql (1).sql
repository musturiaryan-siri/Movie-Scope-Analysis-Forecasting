-- =====================================================================
-- 03_dql.sql  |  DQL: Data Query Language (SELECT)
-- Movie Scope Analysis
-- Each query has a "-- Qn:" label. src/run_sql.py prints the label and
-- the result table. Money is in US$ millions, votes in thousands.
-- Note: "revenue * 1.0 / budget" avoids integer division on SQLite.
-- =====================================================================

-- Q1: Sci-Fi films rated 8.7 or higher (SELECT, FROM, WHERE)
SELECT movie_name, genre, rating
FROM movies
WHERE genre = 'Sci-Fi' AND rating >= 8.7
ORDER BY rating DESC;

-- Q2: Overall totals with aggregate functions
SELECT COUNT(*)                   AS movies,
       SUM(revenue)               AS total_revenue,
       ROUND(AVG(rating), 1)      AS avg_rating,
       MAX(revenue)               AS best_revenue,
       MIN(budget)                AS lowest_budget
FROM movies;

-- Q3: Genres with more than one film (GROUP BY, HAVING, ORDER BY)
SELECT genre,
       COUNT(*)                   AS films,
       ROUND(AVG(rating), 2)      AS avg_rating
FROM movies
GROUP BY genre
HAVING COUNT(*) > 1
ORDER BY avg_rating DESC;

-- Q4: Films from 2013 onward, best rating first
SELECT movie_name, genre, rating
FROM movies
WHERE release_year >= 2013
ORDER BY rating DESC;

-- Q5: Number of films and total revenue per genre
SELECT genre,
       COUNT(*)                   AS films,
       SUM(revenue)               AS total_revenue
FROM movies
GROUP BY genre
ORDER BY total_revenue DESC;

-- Q6: Top 5 rated films with more than 500K votes
SELECT movie_name, rating, votes
FROM movies
WHERE votes > 500
ORDER BY rating DESC, votes DESC
LIMIT 5;

-- Q7: Total and average revenue by genre (SUM and AVG)
SELECT genre,
       SUM(revenue)               AS total,
       ROUND(AVG(revenue), 0)     AS average
FROM movies
GROUP BY genre
ORDER BY total DESC;

-- Q8: Top 5 highest-grossing films
SELECT movie_name, revenue
FROM movies
ORDER BY revenue DESC
LIMIT 5;

-- Q9: INNER JOIN, each review matched to its film (first 5 rows)
SELECT m.movie_name, r.stars
FROM movies m
INNER JOIN reviews r ON m.movie_id = r.movie_id
ORDER BY r.review_id
LIMIT 5;

-- Q10: Join + aggregate, average audience stars per genre
SELECT m.genre,
       COUNT(r.review_id)         AS reviews,
       ROUND(AVG(r.stars), 1)     AS avg_stars
FROM movies m
JOIN reviews r ON m.movie_id = r.movie_id
GROUP BY m.genre
ORDER BY avg_stars DESC;

-- Q11: Profit and verdict per film (CASE)
--      Blockbuster = revenue at least 5x budget, Hit = at least 1x
SELECT movie_name,
       revenue - budget                          AS profit,
       ROUND(revenue * 1.0 / budget, 1)          AS roi,
       CASE
         WHEN revenue * 1.0 / budget >= 5 THEN 'Blockbuster'
         WHEN revenue * 1.0 / budget >= 1 THEN 'Hit'
         ELSE 'Loss'
       END                                       AS verdict
FROM movies
ORDER BY profit DESC;

-- Q12: Return on budget by genre (revenue per $1 of budget)
SELECT genre,
       SUM(budget)                               AS total_budget,
       SUM(revenue)                              AS total_revenue,
       ROUND(SUM(revenue) * 1.0 / SUM(budget), 1) AS roi
FROM movies
GROUP BY genre
ORDER BY roi DESC;

-- Q13: Votes (thousands) by genre, used on the audience dashboard
SELECT genre, SUM(votes) AS total_votes
FROM movies
GROUP BY genre
ORDER BY total_votes DESC;

-- Q14: Return by budget band (does a bigger budget mean a better return?)
SELECT CASE
         WHEN budget < 50  THEN '1 Low   (under 50)'
         WHEN budget < 170 THEN '2 Mid   (50 to 169)'
         ELSE                   '3 High  (170 and above)'
       END                                       AS budget_band,
       COUNT(*)                                  AS films,
       ROUND(SUM(revenue) * 1.0 / SUM(budget), 1) AS roi
FROM movies
GROUP BY budget_band
ORDER BY budget_band;

-- Q15: Global trend, every year (2016 to 2025)
SELECT year, releases, box_office_usd_b
FROM yearly_trends
ORDER BY year;
