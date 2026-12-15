/* Data-quality + reconciliation checks. Run after every load; compare results with Power BI cards. */
USE RetailDW;
GO
-- 1. Last load status
SELECT TOP (5) * FROM dw.EtlLoadLog ORDER BY LoadId DESC;

-- 2. Row counts: staging vs warehouse (difference = removed duplicates / bad rows)
SELECT (SELECT COUNT(*) FROM stg.SalesOrders) AS StgLines,
       (SELECT COUNT(*) FROM dw.FactSales)    AS DwLines;

-- 3. Fact rows mapped to "Unknown" members (should be tiny; investigate if it grows)
SELECT 'Product'  AS Dim, COUNT(*) AS UnknownRows FROM dw.FactSales WHERE ProductKey  = -1 UNION ALL
SELECT 'Customer',        COUNT(*)                FROM dw.FactSales WHERE CustomerKey = -1 UNION ALL
SELECT 'Store',           COUNT(*)                FROM dw.FactSales WHERE StoreKey    = -1;

-- 4. Duplicate business keys in dimensions (must return 0 rows -> 1:* relationships in Power BI)
SELECT ProductID, COUNT(*) AS Cnt FROM dw.DimProduct GROUP BY ProductID HAVING COUNT(*) > 1;

-- 5. Fact dates outside the calendar (time intelligence would break)
SELECT COUNT(*) AS MissingDates FROM dw.FactSales f
WHERE NOT EXISTS (SELECT 1 FROM dw.DimDate d WHERE d.DateKey = f.OrderDateKey);

-- 6. RECONCILIATION: totals by year (must equal the Power BI matrix Year x [Total Sales])
SELECT d.[Year], SUM(f.SalesAmount) AS Sales, SUM(f.CostAmount) AS Cost,
       SUM(f.SalesAmount - f.CostAmount) AS Margin, COUNT(DISTINCT f.OrderID) AS Orders
FROM rpt.vw_FactSales f JOIN rpt.vw_DimDate d ON d.DateKey = f.OrderDateKey
GROUP BY d.[Year] ORDER BY d.[Year];

-- 7. RECONCILIATION: sales vs budget by region for one fiscal year
SELECT s.Region,
       SUM(f.SalesAmount) AS Sales,
       (SELECT SUM(b.BudgetAmount) FROM rpt.vw_FactBudget b JOIN rpt.vw_DimStore s2 ON s2.StoreKey = b.StoreKey
         JOIN rpt.vw_DimDate d2 ON d2.DateKey = b.MonthDateKey
        WHERE s2.Region = s.Region AND d2.FiscalYear = 'FY2026') AS Budget
FROM rpt.vw_FactSales f
JOIN rpt.vw_DimStore s ON s.StoreKey = f.StoreKey
JOIN rpt.vw_DimDate  d ON d.DateKey  = f.OrderDateKey
WHERE d.FiscalYear = 'FY2026'
GROUP BY s.Region ORDER BY s.Region;
