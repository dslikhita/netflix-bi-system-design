-- =============================================================================
-- kpi_queries.sql
-- Regional KPIs for the Netflix BI system (SQLite syntax)
-- Table: netflix_regional (one row per region per quarter, Q1 2018 to Q2 2020)
--   Region, Year, Quarter, Period, Quarter_Index, Revenue_USD, Paid_Members
--
-- Rule from the data mapping: Paid_Members is a point-in-time count.
-- Never SUM it across quarters; take the value at the quarter you need.
-- =============================================================================

-- Q1. Paid-membership growth by region, first quarter (Q1 2018) to latest (Q2 2020)
-- name: growth_by_region
WITH first_q AS (
    SELECT Region, Paid_Members AS Members_Start, Revenue_USD AS Revenue_Start
    FROM netflix_regional
    WHERE Quarter_Index = (SELECT MIN(Quarter_Index) FROM netflix_regional)
),
last_q AS (
    SELECT Region, Paid_Members AS Members_End, Revenue_USD AS Revenue_End
    FROM netflix_regional
    WHERE Quarter_Index = (SELECT MAX(Quarter_Index) FROM netflix_regional)
)
SELECT f.Region,
       f.Members_Start,
       l.Members_End,
       ROUND(100.0 * (l.Members_End - f.Members_Start) / f.Members_Start, 1) AS Member_Growth_Pct,
       ROUND(100.0 * (l.Revenue_End - f.Revenue_Start) / f.Revenue_Start, 1) AS Revenue_Growth_Pct
FROM first_q f
JOIN last_q l USING (Region)
ORDER BY Member_Growth_Pct DESC;

-- Q2. Share of paid members and revenue in the latest quarter
-- name: latest_quarter_share
SELECT Region,
       Paid_Members,
       ROUND(100.0 * Paid_Members / SUM(Paid_Members) OVER (), 1) AS Member_Share_Pct,
       ROUND(100.0 * Revenue_USD  / SUM(Revenue_USD)  OVER (), 1) AS Revenue_Share_Pct
FROM netflix_regional
WHERE Quarter_Index = (SELECT MAX(Quarter_Index) FROM netflix_regional)
ORDER BY Paid_Members DESC;

-- Q3. Quarterly revenue per paid member, first vs latest quarter
--     (quarterly revenue / quarter-end paid members: an approximation)
-- name: revenue_per_member
SELECT Region,
       ROUND(MAX(CASE WHEN Quarter_Index = (SELECT MIN(Quarter_Index) FROM netflix_regional)
                      THEN 1.0 * Revenue_USD / Paid_Members END), 2) AS Rev_per_Member_Start,
       ROUND(MAX(CASE WHEN Quarter_Index = (SELECT MAX(Quarter_Index) FROM netflix_regional)
                      THEN 1.0 * Revenue_USD / Paid_Members END), 2) AS Rev_per_Member_End
FROM netflix_regional
GROUP BY Region
ORDER BY Rev_per_Member_End DESC;

-- Q4. Global paid members at each quarter end (summed across regions, never across quarters)
-- name: global_members_by_quarter
SELECT Period,
       SUM(Paid_Members) AS Global_Paid_Members,
       SUM(Revenue_USD)  AS Global_Revenue_USD
FROM netflix_regional
GROUP BY Quarter_Index, Period
ORDER BY Quarter_Index;

-- Q5. Data-quality checks: every quarter should have all 4 regions and no blanks
-- name: data_quality_checks
SELECT Period,
       COUNT(*) AS Regions_Present,
       SUM(CASE WHEN Revenue_USD IS NULL OR Paid_Members IS NULL THEN 1 ELSE 0 END) AS Blank_Values
FROM netflix_regional
GROUP BY Quarter_Index, Period
HAVING COUNT(*) <> 4 OR Blank_Values > 0;
