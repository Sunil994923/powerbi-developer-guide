# powerbi/

Your Power BI work goes here, one folder per POC, saved as a **Power BI Project (.pbip)** so Git can show readable diffs:

```text
powerbi/
├── themes/retail-exec.json        (POC 05)
├── poc01-import/                  (POC 01)
├── poc01-directquery/
├── poc02-power-query/
├── poc03-model/                   (base model reused by later POCs)
├── ...
└── capstone/                      (POC 12)
```

In Power BI Desktop, use **File → Save as → Power BI project (.pbip)**. Commit the `*.SemanticModel/` and `*.Report/` folders. The local cache files are git-ignored.
