/* Least-privilege account for Power BI (used by Desktop, the gateway and the Service).
   Replace the password locally - NEVER commit a real password.
   SQL authentication must be enabled: SSMS > Server properties > Security > "SQL Server and Windows Authentication mode",
   then restart the SQL Server service. (Or skip this and use Windows authentication.) */
USE [master];
GO
IF SUSER_ID('pbi_reader') IS NULL
    CREATE LOGIN pbi_reader WITH PASSWORD = 'ChangeMe_Local#2026', CHECK_POLICY = ON;
GO
USE RetailDW;
GO
IF USER_ID('pbi_reader') IS NULL
    CREATE USER pbi_reader FOR LOGIN pbi_reader;
GRANT SELECT ON SCHEMA::rpt TO pbi_reader;       -- can read the views ...
DENY  SELECT ON SCHEMA::dw  TO pbi_reader;       -- ... but not the tables behind them
DENY  SELECT ON SCHEMA::stg TO pbi_reader;
GO
