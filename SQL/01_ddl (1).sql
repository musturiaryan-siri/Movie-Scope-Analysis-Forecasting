-- =====================================================================
-- 01_ddl.sql  |  DDL: Data Definition Language
-- Movie Scope Analysis
-- Creates the tables (CREATE), their indexes, and drops old copies (DROP).
-- Runs on SQLite (used by src/run_sql.py) and on MySQL / PostgreSQL.
-- =====================================================================

-- MySQL only: uncomment the next two lines, then run the whole file.
-- CREATE DATABASE movie_scope;
-- USE movie_scope;

-- Start clean (children first, because of the foreign key)
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS yearly_trends;
DROP TABLE IF EXISTS movies;

-- Main table: one row per film. budget and revenue are in US$ millions,
-- votes are in thousands.
CREATE TABLE movies (
    movie_id     INT PRIMARY KEY,
    movie_name   VARCHAR(100) NOT NULL,
    genre        VARCHAR(30)  NOT NULL,
    budget       DECIMAL(8,1),
    revenue      DECIMAL(8,1),
    rating       DECIMAL(3,1),
    release_year INT,
    votes        INT
);

-- Audience reviews: many reviews per film (movie_id is the foreign key)
CREATE TABLE reviews (
    review_id INT PRIMARY KEY,
    movie_id  INT NOT NULL,
    stars     INT NOT NULL CHECK (stars BETWEEN 1 AND 5),
    FOREIGN KEY (movie_id) REFERENCES movies (movie_id)
);

-- Global industry trend, one row per year (illustrative figures)
CREATE TABLE yearly_trends (
    year             INT PRIMARY KEY,
    releases         INT,
    box_office_usd_b DECIMAL(5,1)
);

-- Indexes speed up the genre and join queries
CREATE INDEX idx_movies_genre   ON movies (genre);
CREATE INDEX idx_reviews_movie  ON reviews (movie_id);
