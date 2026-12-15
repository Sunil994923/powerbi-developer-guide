/* =====================================================================
   RetailDW - database, schemas and tables
   Layers:  stg (raw text copies)  ->  dw (typed star schema)  ->  rpt (views for Power BI)
   Run in SSMS against your local SQL Server instance. Safe to re-run.
   ===================================================================== */
IF DB_ID('RetailDW') IS NULL CREATE DATABASE RetailDW;
GO
USE RetailDW;
GO
IF SCHEMA_ID('stg') IS NULL EXEC('CREATE SCHEMA stg');
IF SCHEMA_ID('dw')  IS NULL EXEC('CREATE SCHEMA dw');
IF SCHEMA_ID('rpt') IS NULL EXEC('CREATE SCHEMA rpt');
GO

/* ---------- STAGING: everything as text, exactly like the CSV ---------- */
DROP TABLE IF EXISTS stg.Regions, stg.Stores, stg.Products, stg.Customers, stg.SalesOrders, stg.BudgetWide;
CREATE TABLE stg.Regions    (RegionID nvarchar(20), RegionName nvarchar(100), ManagerEmail nvarchar(200));
CREATE TABLE stg.Stores     (StoreID nvarchar(20), StoreName nvarchar(100), City nvarchar(100), RegionID nvarchar(20));
CREATE TABLE stg.Products   (ProductID nvarchar(20), ProductName nvarchar(200), Subcategory nvarchar(100),
                             Category nvarchar(100), ListPrice nvarchar(30), UnitCost nvarchar(30));
CREATE TABLE stg.Customers  (CustomerID nvarchar(20), CustomerName nvarchar(200), Segment nvarchar(50),
                             City nvarchar(100), RegionID nvarchar(20));
CREATE TABLE stg.SalesOrders(OrderID nvarchar(20), OrderLine nvarchar(10), OrderDate nvarchar(20), ShipDate nvarchar(20),
                             CustomerID nvarchar(20), ProductID nvarchar(20), StoreID nvarchar(20),
                             Quantity nvarchar(10), UnitPrice nvarchar(30), Discount nvarchar(10));
CREATE TABLE stg.BudgetWide (StoreID nvarchar(20), Category nvarchar(100), [Year] nvarchar(10),
                             Jan nvarchar(30), Feb nvarchar(30), Mar nvarchar(30), Apr nvarchar(30), May nvarchar(30), Jun nvarchar(30),
                             Jul nvarchar(30), Aug nvarchar(30), Sep nvarchar(30), Oct nvarchar(30), Nov nvarchar(30), [Dec] nvarchar(30));
GO

/* ---------- WAREHOUSE: typed star schema ---------- */
IF OBJECT_ID('dw.DimDate') IS NULL
CREATE TABLE dw.DimDate (
    DateKey           int         NOT NULL PRIMARY KEY,      -- yyyymmdd
    [Date]            date        NOT NULL UNIQUE,
    [Year]            smallint    NOT NULL,
    QuarterNumber     tinyint     NOT NULL,
    [Quarter]         char(2)     NOT NULL,                  -- Q1..Q4
    MonthNumber       tinyint     NOT NULL,
    [MonthName]       varchar(10) NOT NULL,
    MonthShort        char(3)     NOT NULL,
    YearMonth         int         NOT NULL,                  -- yyyymm (sort key)
    MonthStartDate    date        NOT NULL,
    FiscalYear        varchar(6)  NOT NULL,                  -- FY2027 = Apr-2026 .. Mar-2027
    FiscalMonthNumber tinyint     NOT NULL,                  -- April = 1
    [DayOfWeek]       tinyint     NOT NULL,                  -- Monday = 1
    [DayName]         varchar(10) NOT NULL,
    IsWeekend         bit         NOT NULL
);

IF OBJECT_ID('dw.DimRegion') IS NULL
CREATE TABLE dw.DimRegion (RegionKey int IDENTITY(1,1) PRIMARY KEY, RegionID nvarchar(20) NOT NULL UNIQUE,
                           RegionName nvarchar(100) NOT NULL, ManagerEmail nvarchar(200) NULL);
IF OBJECT_ID('dw.DimStore') IS NULL
CREATE TABLE dw.DimStore  (StoreKey int IDENTITY(1,1) PRIMARY KEY, StoreID nvarchar(20) NOT NULL UNIQUE,
                           StoreName nvarchar(100) NOT NULL, City nvarchar(100) NULL, RegionKey int NOT NULL);
IF OBJECT_ID('dw.DimProduct') IS NULL
CREATE TABLE dw.DimProduct(ProductKey int IDENTITY(1,1) PRIMARY KEY, ProductID nvarchar(20) NOT NULL UNIQUE,
                           ProductName nvarchar(200) NOT NULL, Subcategory nvarchar(100) NOT NULL, Category nvarchar(100) NOT NULL,
                           ListPrice decimal(12,2) NULL, UnitCost decimal(12,2) NULL);
IF OBJECT_ID('dw.DimCustomer') IS NULL
CREATE TABLE dw.DimCustomer(CustomerKey int IDENTITY(1,1) PRIMARY KEY, CustomerID nvarchar(20) NOT NULL UNIQUE,
                           CustomerName nvarchar(200) NOT NULL, Segment nvarchar(50) NOT NULL, City nvarchar(100) NULL,
                           RegionName nvarchar(100) NULL);

IF OBJECT_ID('dw.FactSales') IS NULL
CREATE TABLE dw.FactSales (
    SalesKey     bigint IDENTITY(1,1) PRIMARY KEY,
    OrderID      nvarchar(20)  NOT NULL,
    OrderLine    smallint      NOT NULL,
    OrderDateKey int           NOT NULL,
    ShipDateKey  int           NOT NULL,
    CustomerKey  int           NOT NULL,
    ProductKey   int           NOT NULL,
    StoreKey     int           NOT NULL,
    Quantity     int           NOT NULL,
    UnitPrice    decimal(12,2) NOT NULL,
    Discount     decimal(4,2)  NOT NULL,
    SalesAmount  decimal(14,2) NOT NULL,
    CostAmount   decimal(14,2) NOT NULL,
    LoadedAt     datetime2(0)  NOT NULL DEFAULT SYSDATETIME()
);
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_FactSales_OrderDateKey')
    CREATE INDEX IX_FactSales_OrderDateKey ON dw.FactSales(OrderDateKey)
    INCLUDE (ProductKey, StoreKey, CustomerKey, SalesAmount, CostAmount, Quantity);   -- helps incremental refresh + DirectQuery

IF OBJECT_ID('dw.FactBudget') IS NULL
CREATE TABLE dw.FactBudget (MonthDateKey int NOT NULL, StoreKey int NOT NULL, Category nvarchar(100) NOT NULL,
                            BudgetAmount decimal(14,2) NOT NULL);

/* security mapping for dynamic RLS (POC 07) and ETL audit log */
IF OBJECT_ID('dw.SecUserRegion') IS NULL
CREATE TABLE dw.SecUserRegion (UserEmail nvarchar(200) NOT NULL, RegionKey int NOT NULL,
                               CONSTRAINT PK_SecUserRegion PRIMARY KEY (UserEmail, RegionKey));
IF OBJECT_ID('dw.EtlLoadLog') IS NULL
CREATE TABLE dw.EtlLoadLog (LoadId int IDENTITY(1,1) PRIMARY KEY, StartedAt datetime2(0) NOT NULL,
                            FinishedAt datetime2(0) NULL, SalesRows int NULL, [Status] varchar(20) NOT NULL,
                            ErrorMessage nvarchar(4000) NULL);
GO
