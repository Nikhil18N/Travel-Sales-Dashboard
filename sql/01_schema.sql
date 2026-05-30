-- ============================================================
-- Project 1: Travel Agency Sales Dashboard
-- File: 01_schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS travel_agency;
USE travel_agency;

DROP TABLE IF EXISTS bookings;

CREATE TABLE bookings (
    booking_id      VARCHAR(10)    PRIMARY KEY,
    customer_id     VARCHAR(10)    NOT NULL,
    booking_date    DATE           NOT NULL,
    region          VARCHAR(30)    NOT NULL,
    package_type    VARCHAR(30)    NOT NULL,
    status          VARCHAR(15)    NOT NULL,        -- Confirmed / Cancelled / Pending
    amount          DECIMAL(10,2)  NOT NULL DEFAULT 0,
    duration_days   INT            NOT NULL,
    num_passengers  INT            NOT NULL,
    agent_id        VARCHAR(10)    NOT NULL,
    travel_month    VARCHAR(7)     NOT NULL,         -- YYYY-MM
    quarter         VARCHAR(10)    NOT NULL          -- Q1-2024 etc.
);

-- Load data (update path to wherever you saved the CSV)
-- LOAD DATA INFILE '/path/to/travel_bookings.csv'
-- INTO TABLE bookings
-- FIELDS TERMINATED BY ','
-- ENCLOSED BY '"'
-- LINES TERMINATED BY '\n'
-- IGNORE 1 ROWS;
