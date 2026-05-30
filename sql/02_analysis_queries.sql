-- ============================================================
-- Project 1: Travel Agency Sales Dashboard
-- File: 02_analysis_queries.sql
-- All queries run against the `bookings` table
-- ============================================================

USE travel_agency;

-- ──────────────────────────────────────────
-- 1. Overall KPI Summary
-- ──────────────────────────────────────────
SELECT
    COUNT(*)                                          AS total_bookings,
    SUM(CASE WHEN status = 'Confirmed'  THEN 1 END)  AS confirmed,
    SUM(CASE WHEN status = 'Cancelled'  THEN 1 END)  AS cancelled,
    SUM(CASE WHEN status = 'Pending'    THEN 1 END)  AS pending,
    ROUND(SUM(amount), 2)                             AS total_revenue,
    ROUND(AVG(amount), 2)                             AS avg_booking_value,
    ROUND(
        SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    )                                                 AS conversion_rate_pct
FROM bookings;


-- ──────────────────────────────────────────
-- 2. Revenue & Conversion by Quarter
--    (Shows the Q3 drop clearly)
-- ──────────────────────────────────────────
SELECT
    quarter,
    COUNT(*)                                                        AS total_bookings,
    SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END)          AS confirmed,
    ROUND(SUM(amount), 2)                                           AS revenue,
    ROUND(
        SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    )                                                               AS conversion_pct,
    ROUND(AVG(CASE WHEN status = 'Confirmed' THEN amount END), 2)  AS avg_confirmed_value
FROM bookings
GROUP BY quarter
ORDER BY quarter;


-- ──────────────────────────────────────────
-- 3. Revenue by Region
-- ──────────────────────────────────────────
SELECT
    region,
    COUNT(*)                                              AS total_bookings,
    SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) AS confirmed_bookings,
    ROUND(SUM(amount), 2)                                 AS total_revenue,
    ROUND(
        SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    )                                                     AS conversion_pct
FROM bookings
GROUP BY region
ORDER BY total_revenue DESC;


-- ──────────────────────────────────────────
-- 4. Package Performance
-- ──────────────────────────────────────────
SELECT
    package_type,
    COUNT(*)                                               AS total_bookings,
    ROUND(SUM(amount), 2)                                  AS total_revenue,
    ROUND(AVG(CASE WHEN status='Confirmed' THEN amount END), 2) AS avg_value,
    ROUND(
        SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    )                                                      AS conversion_pct,
    SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) AS cancellations
FROM bookings
GROUP BY package_type
ORDER BY total_revenue DESC;


-- ──────────────────────────────────────────
-- 5. Monthly Revenue Trend (2023 + 2024)
-- ──────────────────────────────────────────
SELECT
    travel_month,
    COUNT(*)                                               AS bookings,
    SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) AS confirmed,
    ROUND(SUM(amount), 2)                                  AS revenue,
    ROUND(
        SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    )                                                      AS conversion_pct
FROM bookings
GROUP BY travel_month
ORDER BY travel_month;


-- ──────────────────────────────────────────
-- 6. Q3 vs Non-Q3 Deep Dive
--    (The 23% conversion drop analysis)
-- ──────────────────────────────────────────
SELECT
    CASE
        WHEN MONTH(booking_date) IN (7, 8, 9) THEN 'Q3 (Jul-Sep)'
        ELSE 'Non-Q3'
    END                                                          AS period,
    COUNT(*)                                                     AS total_bookings,
    SUM(CASE WHEN status = 'Confirmed'  THEN 1 ELSE 0 END)      AS confirmed,
    SUM(CASE WHEN status = 'Cancelled'  THEN 1 ELSE 0 END)      AS cancelled,
    ROUND(SUM(amount), 2)                                        AS revenue,
    ROUND(
        SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    )                                                            AS conversion_pct,
    ROUND(
        SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    )                                                            AS cancellation_pct
FROM bookings
GROUP BY period;


-- ──────────────────────────────────────────
-- 7. Top 10 Agents by Revenue
-- ──────────────────────────────────────────
SELECT
    agent_id,
    COUNT(*)                                               AS total_bookings,
    SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) AS confirmed,
    ROUND(SUM(amount), 2)                                  AS total_revenue,
    ROUND(
        SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    )                                                      AS conversion_pct
FROM bookings
GROUP BY agent_id
ORDER BY total_revenue DESC
LIMIT 10;


-- ──────────────────────────────────────────
-- 8. CTE: Quarterly Revenue with MoM Change
--    (Window function — shows SQL depth)
-- ──────────────────────────────────────────
WITH quarterly_revenue AS (
    SELECT
        quarter,
        ROUND(SUM(amount), 2)  AS revenue,
        COUNT(*)               AS bookings,
        ROUND(
            SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
        )                      AS conversion_pct
    FROM bookings
    GROUP BY quarter
)
SELECT
    quarter,
    revenue,
    bookings,
    conversion_pct,
    LAG(revenue)       OVER (ORDER BY quarter)  AS prev_quarter_revenue,
    LAG(conversion_pct) OVER (ORDER BY quarter) AS prev_quarter_conversion,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY quarter)) * 100.0
        / NULLIF(LAG(revenue) OVER (ORDER BY quarter), 0), 2
    )                                            AS revenue_growth_pct,
    ROUND(
        conversion_pct - LAG(conversion_pct) OVER (ORDER BY quarter), 2
    )                                            AS conversion_change_pp
FROM quarterly_revenue
ORDER BY quarter;


-- ──────────────────────────────────────────
-- 9. Revenue Ranking by Region per Quarter
--    (Window RANK — advanced)
-- ──────────────────────────────────────────
WITH region_quarter AS (
    SELECT
        quarter,
        region,
        ROUND(SUM(amount), 2)  AS revenue,
        COUNT(*)               AS bookings
    FROM bookings
    WHERE status = 'Confirmed'
    GROUP BY quarter, region
)
SELECT
    quarter,
    region,
    revenue,
    bookings,
    RANK() OVER (PARTITION BY quarter ORDER BY revenue DESC) AS revenue_rank
FROM region_quarter
ORDER BY quarter, revenue_rank;


-- ──────────────────────────────────────────
-- 10. Cancellation Rate by Package & Quarter
--     (For the business report recommendations)
-- ──────────────────────────────────────────
SELECT
    package_type,
    quarter,
    COUNT(*)  AS total,
    SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) AS cancellations,
    ROUND(
        SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    )  AS cancellation_rate_pct
FROM bookings
GROUP BY package_type, quarter
ORDER BY package_type, quarter;
