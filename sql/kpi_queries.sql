-- Retail Sales BI — KPI queries (SQLite / ANSI-style SQL)
-- Tables: fact_sales, dim_product, dim_store

-- 1. Headline KPIs by year
SELECT strftime('%Y', OrderDate)                       AS Year,
       ROUND(SUM(SalesAmount), 0)                      AS Revenue,
       ROUND(SUM(SalesAmount - CostAmount), 0)         AS GrossProfit,
       ROUND(100.0 * SUM(SalesAmount - CostAmount) / SUM(SalesAmount), 1) AS MarginPct,
       COUNT(DISTINCT OrderID)                         AS Orders,
       ROUND(SUM(SalesAmount) / COUNT(DISTINCT OrderID), 0) AS AvgOrderValue
FROM fact_sales
GROUP BY Year;

-- 2. Revenue and margin by category
SELECT p.Category,
       ROUND(SUM(f.SalesAmount), 0) AS Revenue,
       ROUND(100.0 * SUM(f.SalesAmount - f.CostAmount) / SUM(f.SalesAmount), 1) AS MarginPct
FROM fact_sales f
JOIN dim_product p ON p.ProductID = f.ProductID
GROUP BY p.Category
ORDER BY Revenue DESC;

-- 3. Year-over-year growth by region
WITH r AS (
  SELECT s.Region, strftime('%Y', f.OrderDate) AS Year, SUM(f.SalesAmount) AS Revenue
  FROM fact_sales f JOIN dim_store s ON s.StoreID = f.StoreID
  GROUP BY s.Region, Year
)
SELECT cur.Region,
       ROUND(prev.Revenue, 0) AS Revenue2024,
       ROUND(cur.Revenue, 0)  AS Revenue2025,
       ROUND(100.0 * (cur.Revenue - prev.Revenue) / prev.Revenue, 1) AS YoYPct
FROM r cur JOIN r prev ON prev.Region = cur.Region AND prev.Year = '2024'
WHERE cur.Year = '2025'
ORDER BY YoYPct DESC;

-- 4. Top 5 products by revenue with rank
SELECT * FROM (
  SELECT p.ProductName, p.Category, ROUND(SUM(f.SalesAmount), 0) AS Revenue,
         RANK() OVER (ORDER BY SUM(f.SalesAmount) DESC) AS RevenueRank
  FROM fact_sales f JOIN dim_product p ON p.ProductID = f.ProductID
  GROUP BY p.ProductName, p.Category
) WHERE RevenueRank <= 5;

-- 5. Discount impact on margin
SELECT CASE WHEN DiscountPct = 0 THEN 'No discount'
            WHEN DiscountPct <= 0.10 THEN '1-10%'
            ELSE '>10%' END AS DiscountBand,
       COUNT(*) AS OrderLines,
       ROUND(100.0 * SUM(SalesAmount - CostAmount) / SUM(SalesAmount), 1) AS MarginPct
FROM fact_sales
GROUP BY DiscountBand;

-- 6. Monthly revenue with running total
SELECT Month, Revenue,
       SUM(Revenue) OVER (PARTITION BY substr(Month,1,4) ORDER BY Month) AS RunningTotalYTD
FROM (
  SELECT strftime('%Y-%m', OrderDate) AS Month, ROUND(SUM(SalesAmount), 0) AS Revenue
  FROM fact_sales GROUP BY Month
);
