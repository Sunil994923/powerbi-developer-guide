/* Reporting views = the contract between the warehouse and Power BI.
   Power BI connects ONLY to the rpt schema. Rename/restructure dw tables freely; keep these views stable. */
USE RetailDW;
GO
CREATE OR ALTER VIEW rpt.vw_DimDate AS
SELECT DateKey, [Date], [Year], QuarterNumber, [Quarter], MonthNumber, [MonthName], MonthShort, YearMonth,
       MonthStartDate, FiscalYear, FiscalMonthNumber, [DayOfWeek], [DayName], IsWeekend
FROM dw.DimDate;
GO
CREATE OR ALTER VIEW rpt.vw_DimProduct AS
SELECT ProductKey, ProductID, ProductName, Subcategory, Category, ListPrice
FROM dw.DimProduct;                                   -- UnitCost deliberately not exposed
GO
CREATE OR ALTER VIEW rpt.vw_DimCategory AS            -- conformed dimension shared by Sales (via Product) and Budget
SELECT DISTINCT Category FROM dw.DimProduct;
GO
CREATE OR ALTER VIEW rpt.vw_DimCustomer AS
SELECT CustomerKey, CustomerID, CustomerName, Segment, City, RegionName AS CustomerRegion
FROM dw.DimCustomer;
GO
CREATE OR ALTER VIEW rpt.vw_DimStore AS               -- region is denormalised into the store (star, not snowflake)
SELECT s.StoreKey, s.StoreID, s.StoreName, s.City, s.RegionKey, r.RegionName AS Region
FROM dw.DimStore s JOIN dw.DimRegion r ON r.RegionKey = s.RegionKey;
GO
CREATE OR ALTER VIEW rpt.vw_FactSales AS
SELECT f.OrderID, f.OrderLine, f.OrderDateKey, f.ShipDateKey, f.CustomerKey, f.ProductKey, f.StoreKey,
       f.Quantity, f.UnitPrice, f.Discount, f.SalesAmount, f.CostAmount,
       CAST(d.[Date] AS datetime) AS OrderDate,      -- datetime column used by incremental refresh (POC 06)
       CAST(f.LoadedAt AS datetime) AS LoadedAt      -- "detect data changes" column (POC 06)
FROM dw.FactSales f JOIN dw.DimDate d ON d.DateKey = f.OrderDateKey;
GO
CREATE OR ALTER VIEW rpt.vw_AggSalesDaily AS          -- aggregation table for the composite model (POC 10)
SELECT f.OrderDateKey, f.StoreKey, p.Category,
       SUM(f.SalesAmount) AS SalesAmount, SUM(f.CostAmount) AS CostAmount,
       SUM(f.Quantity) AS Quantity, COUNT_BIG(*) AS SalesRows
FROM dw.FactSales f JOIN dw.DimProduct p ON p.ProductKey = f.ProductKey
GROUP BY f.OrderDateKey, f.StoreKey, p.Category;
GO
CREATE OR ALTER VIEW rpt.vw_FactBudget AS
SELECT MonthDateKey, StoreKey, Category, BudgetAmount FROM dw.FactBudget;
GO
CREATE OR ALTER VIEW rpt.vw_SecUserRegion AS
SELECT UserEmail, RegionKey FROM dw.SecUserRegion;
GO
CREATE OR ALTER VIEW rpt.vw_LastLoad AS               -- "data as of" card on reports
SELECT TOP (1) FinishedAt AS LastLoadedAt, SalesRows
FROM dw.EtlLoadLog WHERE [Status] = 'Succeeded' ORDER BY LoadId DESC;
GO
