/* Loads stg -> dw: cleans text, converts types, maps business keys to surrogate keys,
   de-duplicates sales lines, unpivots the budget, refreshes the RLS mapping, writes an audit row.
   Called by etl/load_to_sql.py after staging is filled.   EXEC dw.usp_LoadWarehouse;   */
USE RetailDW;
GO
CREATE OR ALTER PROCEDURE dw.usp_LoadWarehouse
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    DECLARE @LoadId int;
    INSERT dw.EtlLoadLog (StartedAt, [Status]) VALUES (SYSDATETIME(), 'Running');
    SET @LoadId = SCOPE_IDENTITY();

    BEGIN TRY
        BEGIN TRAN;

        /* 1. "Unknown" members (key -1) so fact rows never lose their dimension */
        IF NOT EXISTS (SELECT 1 FROM dw.DimRegion WHERE RegionKey = -1)
        BEGIN SET IDENTITY_INSERT dw.DimRegion ON;
              INSERT dw.DimRegion (RegionKey, RegionID, RegionName) VALUES (-1, 'UNK', 'Unknown');
              SET IDENTITY_INSERT dw.DimRegion OFF; END
        IF NOT EXISTS (SELECT 1 FROM dw.DimStore WHERE StoreKey = -1)
        BEGIN SET IDENTITY_INSERT dw.DimStore ON;
              INSERT dw.DimStore (StoreKey, StoreID, StoreName, RegionKey) VALUES (-1, 'UNK', 'Unknown', -1);
              SET IDENTITY_INSERT dw.DimStore OFF; END
        IF NOT EXISTS (SELECT 1 FROM dw.DimProduct WHERE ProductKey = -1)
        BEGIN SET IDENTITY_INSERT dw.DimProduct ON;
              INSERT dw.DimProduct (ProductKey, ProductID, ProductName, Subcategory, Category) VALUES (-1, 'UNK', 'Unknown', 'Unknown', 'Unknown');
              SET IDENTITY_INSERT dw.DimProduct OFF; END
        IF NOT EXISTS (SELECT 1 FROM dw.DimCustomer WHERE CustomerKey = -1)
        BEGIN SET IDENTITY_INSERT dw.DimCustomer ON;
              INSERT dw.DimCustomer (CustomerKey, CustomerID, CustomerName, Segment) VALUES (-1, 'UNK', 'Unknown', 'Unknown');
              SET IDENTITY_INSERT dw.DimCustomer OFF; END

        /* 2. Dimensions: upsert on the business key (surrogate keys stay stable between loads) */
        MERGE dw.DimRegion AS t
        USING (SELECT TRIM(RegionID) AS RegionID, TRIM(RegionName) AS RegionName, LOWER(TRIM(ManagerEmail)) AS ManagerEmail
               FROM stg.Regions) AS s
        ON t.RegionID = s.RegionID
        WHEN MATCHED THEN UPDATE SET RegionName = s.RegionName, ManagerEmail = s.ManagerEmail
        WHEN NOT MATCHED THEN INSERT (RegionID, RegionName, ManagerEmail) VALUES (s.RegionID, s.RegionName, s.ManagerEmail);

        MERGE dw.DimStore AS t
        USING (SELECT TRIM(s.StoreID) AS StoreID, TRIM(s.StoreName) AS StoreName, TRIM(s.City) AS City,
                      COALESCE(r.RegionKey, -1) AS RegionKey
               FROM stg.Stores s LEFT JOIN dw.DimRegion r ON r.RegionID = TRIM(s.RegionID)) AS s
        ON t.StoreID = s.StoreID
        WHEN MATCHED THEN UPDATE SET StoreName = s.StoreName, City = s.City, RegionKey = s.RegionKey
        WHEN NOT MATCHED THEN INSERT (StoreID, StoreName, City, RegionKey) VALUES (s.StoreID, s.StoreName, s.City, s.RegionKey);

        MERGE dw.DimProduct AS t
        USING (SELECT TRIM(ProductID) AS ProductID, TRIM(ProductName) AS ProductName, TRIM(Subcategory) AS Subcategory,
                      TRIM(Category) AS Category, TRY_CAST(ListPrice AS decimal(12,2)) AS ListPrice,
                      TRY_CAST(UnitCost AS decimal(12,2)) AS UnitCost
               FROM stg.Products) AS s
        ON t.ProductID = s.ProductID
        WHEN MATCHED THEN UPDATE SET ProductName = s.ProductName, Subcategory = s.Subcategory, Category = s.Category,
                                     ListPrice = s.ListPrice, UnitCost = s.UnitCost
        WHEN NOT MATCHED THEN INSERT (ProductID, ProductName, Subcategory, Category, ListPrice, UnitCost)
                              VALUES (s.ProductID, s.ProductName, s.Subcategory, s.Category, s.ListPrice, s.UnitCost);

        MERGE dw.DimCustomer AS t
        USING (SELECT TRIM(c.CustomerID) AS CustomerID,
                      TRIM(c.CustomerName) AS CustomerName,                 -- fixes trailing spaces
                      CASE LOWER(TRIM(c.Segment))                           -- fixes inconsistent casing
                           WHEN 'consumer' THEN 'Consumer' WHEN 'corporate' THEN 'Corporate'
                           WHEN 'small business' THEN 'Small Business' ELSE 'Unknown' END AS Segment,
                      TRIM(c.City) AS City, r.RegionName
               FROM stg.Customers c LEFT JOIN dw.DimRegion r ON r.RegionID = TRIM(c.RegionID)) AS s
        ON t.CustomerID = s.CustomerID
        WHEN MATCHED THEN UPDATE SET CustomerName = s.CustomerName, Segment = s.Segment, City = s.City, RegionName = s.RegionName
        WHEN NOT MATCHED THEN INSERT (CustomerID, CustomerName, Segment, City, RegionName)
                              VALUES (s.CustomerID, s.CustomerName, s.Segment, s.City, s.RegionName);

        /* 3. Fact sales: full reload, de-duplicated, keys looked up, amounts calculated */
        TRUNCATE TABLE dw.FactSales;
        WITH src AS (
            SELECT so.*, ROW_NUMBER() OVER (PARTITION BY TRIM(so.OrderID), so.OrderLine ORDER BY (SELECT NULL)) AS rn
            FROM stg.SalesOrders so
        )
        INSERT dw.FactSales (OrderID, OrderLine, OrderDateKey, ShipDateKey, CustomerKey, ProductKey, StoreKey,
                             Quantity, UnitPrice, Discount, SalesAmount, CostAmount)
        SELECT  TRIM(s.OrderID),
                TRY_CAST(s.OrderLine AS smallint),
                YEAR(x.od) * 10000 + MONTH(x.od) * 100 + DAY(x.od),
                YEAR(x.sd) * 10000 + MONTH(x.sd) * 100 + DAY(x.sd),
                COALESCE(c.CustomerKey, -1),
                COALESCE(p.ProductKey, -1),
                COALESCE(st.StoreKey, -1),
                x.qty, x.price, x.disc,
                ROUND(x.qty * x.price * (1 - x.disc), 2),
                ROUND(x.qty * COALESCE(p.UnitCost, 0), 2)
        FROM src s
        CROSS APPLY (SELECT TRY_CONVERT(date, s.OrderDate, 23) AS od,
                            TRY_CONVERT(date, s.ShipDate, 23)  AS sd,
                            TRY_CAST(s.Quantity  AS int)           AS qty,
                            TRY_CAST(s.UnitPrice AS decimal(12,2)) AS price,
                            TRY_CAST(s.Discount  AS decimal(4,2))  AS disc) x
        LEFT JOIN dw.DimCustomer c  ON c.CustomerID = TRIM(s.CustomerID)
        LEFT JOIN dw.DimProduct  p  ON p.ProductID  = TRIM(s.ProductID)
        LEFT JOIN dw.DimStore    st ON st.StoreID   = TRIM(s.StoreID)
        WHERE s.rn = 1 AND x.od IS NOT NULL AND x.sd IS NOT NULL
          AND x.qty IS NOT NULL AND x.price IS NOT NULL AND x.disc IS NOT NULL;

        DECLARE @SalesRows int = @@ROWCOUNT;

        /* 4. Budget: unpivot 12 month columns -> one row per month */
        TRUNCATE TABLE dw.FactBudget;
        INSERT dw.FactBudget (MonthDateKey, StoreKey, Category, BudgetAmount)
        SELECT TRY_CAST(b.[Year] AS int) * 10000 + m.MonthNo * 100 + 1,
               COALESCE(st.StoreKey, -1),
               TRIM(b.Category),
               TRY_CAST(m.Amount AS decimal(14,2))
        FROM stg.BudgetWide b
        CROSS APPLY (VALUES (1, b.Jan), (2, b.Feb), (3, b.Mar), (4, b.Apr), (5, b.May), (6, b.Jun),
                            (7, b.Jul), (8, b.Aug), (9, b.Sep), (10, b.Oct), (11, b.Nov), (12, b.[Dec])) AS m (MonthNo, Amount)
        LEFT JOIN dw.DimStore st ON st.StoreID = TRIM(b.StoreID)
        WHERE TRY_CAST(m.Amount AS decimal(14,2)) IS NOT NULL AND TRY_CAST(b.[Year] AS int) IS NOT NULL;

        /* 5. RLS mapping: each regional manager -> their region (POC 07) */
        DELETE dw.SecUserRegion WHERE UserEmail LIKE 'manager.%@contoso.example';
        INSERT dw.SecUserRegion (UserEmail, RegionKey)
        SELECT ManagerEmail, RegionKey FROM dw.DimRegion WHERE RegionKey > 0 AND ManagerEmail IS NOT NULL;

        COMMIT;
        UPDATE dw.EtlLoadLog SET FinishedAt = SYSDATETIME(), SalesRows = @SalesRows, [Status] = 'Succeeded' WHERE LoadId = @LoadId;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        UPDATE dw.EtlLoadLog SET FinishedAt = SYSDATETIME(), [Status] = 'Failed', ErrorMessage = ERROR_MESSAGE() WHERE LoadId = @LoadId;
        THROW;
    END CATCH
END
GO
