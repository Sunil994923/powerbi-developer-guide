/* Builds the calendar dimension. Re-runnable.
   EXEC dw.usp_BuildDimDate @StartDate = '2023-01-01', @EndDate = '2027-12-31';  */
USE RetailDW;
GO
CREATE OR ALTER PROCEDURE dw.usp_BuildDimDate
    @StartDate date = '2023-01-01',
    @EndDate   date = '2027-12-31'
AS
BEGIN
    SET NOCOUNT ON;
    TRUNCATE TABLE dw.DimDate;

    WITH n AS (
        SELECT TOP (DATEDIFF(DAY, @StartDate, @EndDate) + 1)
               ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) - 1 AS i
        FROM sys.all_objects a CROSS JOIN sys.all_objects b
    ), d AS (
        SELECT DATEADD(DAY, i, @StartDate) AS dt FROM n
    )
    INSERT dw.DimDate (DateKey, [Date], [Year], QuarterNumber, [Quarter], MonthNumber, [MonthName], MonthShort,
                       YearMonth, MonthStartDate, FiscalYear, FiscalMonthNumber, [DayOfWeek], [DayName], IsWeekend)
    SELECT  YEAR(dt) * 10000 + MONTH(dt) * 100 + DAY(dt),
            dt,
            YEAR(dt),
            DATEPART(QUARTER, dt),
            CONCAT('Q', DATEPART(QUARTER, dt)),
            MONTH(dt),
            DATENAME(MONTH, dt),
            LEFT(DATENAME(MONTH, dt), 3),
            YEAR(dt) * 100 + MONTH(dt),
            DATEFROMPARTS(YEAR(dt), MONTH(dt), 1),
            CONCAT('FY', CASE WHEN MONTH(dt) >= 4 THEN YEAR(dt) + 1 ELSE YEAR(dt) END),
            (MONTH(dt) + 8) % 12 + 1,
            DATEDIFF(DAY, '19000101', dt) % 7 + 1,          -- 1900-01-01 was a Monday -> independent of @@DATEFIRST
            DATENAME(WEEKDAY, dt),
            CASE WHEN DATEDIFF(DAY, '19000101', dt) % 7 >= 5 THEN 1 ELSE 0 END
    FROM d;
END
GO
