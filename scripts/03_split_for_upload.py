"""Split FactSales.csv into parts under 9 MB for upload to OneDrive.

Power BI online (Power Query) then reads the whole folder and appends the parts
back into one FactSales table, so the model still has one fact table.
"""
from pathlib import Path
import math
import pandas as pd

MODEL = Path(__file__).resolve().parents[1] / "data" / "model"
OUT = MODEL / "upload"


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.csv"):
        old.unlink()
    fact = pd.read_csv(MODEL / "FactSales.csv")
    size = (MODEL / "FactSales.csv").stat().st_size
    parts = math.ceil(size / 8.5e6)
    rows = math.ceil(len(fact) / parts)
    for i in range(parts):
        chunk = fact.iloc[i * rows:(i + 1) * rows]
        chunk.to_csv(OUT / f"FactSales_part{i + 1}.csv", index=False)
    for f in MODEL.glob("*.csv"):
        if f.name != "FactSales.csv":
            (OUT / f.name).write_bytes(f.read_bytes())
    for f in sorted(OUT.iterdir()):
        print(f"{f.name:28s} {f.stat().st_size / 1e6:6.2f} MB")


if __name__ == "__main__":
    main()
