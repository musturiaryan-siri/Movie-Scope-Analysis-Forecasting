-- =====================================================================
-- 04_tcl.sql  |  TCL: Transaction Control Language
-- Movie Scope Analysis
-- BEGIN, SAVEPOINT, ROLLBACK and COMMIT keep changes safe: either the
-- whole group of changes is saved, or none of it is.
-- =====================================================================

-- ---- Example 1: a mistake that is rolled back ------------------------
BEGIN;

-- Oops: Joker is accidentally inserted a second time (duplicate row)
INSERT INTO movies VALUES (11, 'Joker', 'Drama', 55, 1074, 8.4, 2019, 1500);

-- T1: inside the transaction the table shows 11 films
SELECT COUNT(*) AS films_inside_transaction FROM movies;

ROLLBACK;

-- T2: after ROLLBACK the duplicate is gone, back to 10 films
SELECT COUNT(*) AS films_after_rollback FROM movies;

-- ---- Example 2: SAVEPOINT, undo only part of the work ----------------
BEGIN;

UPDATE movies SET rating = 8.9 WHERE movie_name = 'Inception';
SAVEPOINT after_rating_fix;

UPDATE movies SET revenue = 0 WHERE movie_name = 'Avatar';   -- wrong change
ROLLBACK TO after_rating_fix;                                -- undo only this

-- T3: Inception keeps the new rating, Avatar keeps its revenue
SELECT movie_name, rating, revenue
FROM movies
WHERE movie_name IN ('Inception', 'Avatar')
ORDER BY movie_id;

ROLLBACK;   -- this demo should not change the real data, so undo it all

-- ---- Example 3: a change that is saved with COMMIT -------------------
BEGIN;
UPDATE movies SET genre = TRIM(genre);       -- harmless cleaning step
COMMIT;

-- T4: data is unchanged and still 10 films, the transaction is saved
SELECT COUNT(*) AS films_after_commit FROM movies;
