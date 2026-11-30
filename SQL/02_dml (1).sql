-- =====================================================================
-- 02_dml.sql  |  DML: Data Manipulation Language
-- Movie Scope Analysis
-- INSERT the data, then UPDATE / DELETE to clean it.
-- (reviews are loaded from data/reviews.csv, see the note below.)
-- =====================================================================

-- ---- INSERT: movies --------------------------------------------------
INSERT INTO movies VALUES (1,  'Avatar',          'Sci-Fi',    237,  2923, 7.9, 2009, 1400);
INSERT INTO movies VALUES (2,  'Titanic',         'Romance',   200,  2264, 7.9, 1997, 1250);
INSERT INTO movies VALUES (3,  'Frozen',          'Animation', 150,  1280, 7.4, 2013, 640);
INSERT INTO movies VALUES (4,  'Joker',           'Drama',     55,   1074, 8.4, 2019, 1500);
INSERT INTO movies VALUES (5,  'The Dark Knight', 'Action',    185,  1006, 9.0, 2008, 2700);
INSERT INTO movies VALUES (6,  'Inception',       'Sci-Fi',    160,  836,  8.8, 2010, 2400);
INSERT INTO movies VALUES (7,  'Interstellar',    'Sci-Fi',    165,  701,  8.7, 2014, 2000);
INSERT INTO movies VALUES (8,  'The Conjuring',   'Horror',    20,   319,  7.5, 2013, 570);
INSERT INTO movies VALUES (9,  'Parasite',        'Thriller',  15,   262,  8.5, 2019, 900);
INSERT INTO movies VALUES (10, 'Get Out',         'Horror',    4.5,  255,  7.7, 2017, 650);

-- ---- INSERT: yearly_trends ------------------------------------------
INSERT INTO yearly_trends VALUES (2016, 650, 11.4);
INSERT INTO yearly_trends VALUES (2017, 640, 11.1);
INSERT INTO yearly_trends VALUES (2018, 660, 11.9);
INSERT INTO yearly_trends VALUES (2019, 690, 11.4);
INSERT INTO yearly_trends VALUES (2020, 260, 2.2);
INSERT INTO yearly_trends VALUES (2021, 370, 4.5);
INSERT INTO yearly_trends VALUES (2022, 520, 7.4);
INSERT INTO yearly_trends VALUES (2023, 600, 8.9);
INSERT INTO yearly_trends VALUES (2024, 630, 8.7);
INSERT INTO yearly_trends VALUES (2025, 660, 9.2);

-- ---- reviews ---------------------------------------------------------
-- The 2,250 review rows live in data/reviews.csv.
--   * src/run_sql.py loads them automatically after this file runs.
--   * On MySQL use the Table Data Import Wizard, or:
--       LOAD DATA LOCAL INFILE 'data/reviews.csv' INTO TABLE reviews
--       FIELDS TERMINATED BY ',' IGNORE 1 LINES;

-- ---- UPDATE: standardise labels (cleaning step) ---------------------
UPDATE movies SET genre = 'Sci-Fi' WHERE genre IN ('SciFi', 'Sci Fi', 'sci-fi');
UPDATE movies SET genre = TRIM(genre);

-- ---- DELETE: remove unusable rows (cleaning step) -------------------
-- Rows with a missing budget or zero revenue cannot be used for ROI.
-- Nothing is removed from this clean sample, but the rule is kept so
-- the same file works on a messier dataset.
DELETE FROM movies WHERE budget IS NULL OR revenue = 0;
