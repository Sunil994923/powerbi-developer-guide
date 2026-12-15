# data/raw/

Synthetic source files are created here by:

```powershell
python etl/generate_data.py            # ~300k sales lines
python etl/generate_data.py --rows 5000000
```

The CSVs are git-ignored because they are large and can be regenerated at any time with the same `--seed`.
