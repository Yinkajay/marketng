"""Print the raw snapshot's basic facts and real examples; write no data files."""

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    source = json.loads((ROOT / "data/source.json").read_text())
    df = pd.read_parquet(ROOT / source["local_path"], engine="pyarrow")

    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Date range: {df['date'].min():%Y-%m-%d} to {df['date'].max():%Y-%m-%d}")
    print(f"Day-of-month labels: {sorted(df['date'].dt.day.dropna().unique().tolist())}")
    for column in ["currency", "unit", "pricetype", "priceflag"]:
        print(f"{column}: {sorted(df[column].dropna().unique().tolist())}")

    columns = ["date", "market", "commodity", "price", "currency", "unit", "pricetype", "priceflag"]
    print("\nFirst three raw rows:")
    print(df[columns].head(3).to_string(index=False))
    print("\nFirst two rows labelled Retail (display selection only):")
    print(df.loc[df["pricetype"].eq("Retail"), columns].head(2).to_string(index=False))
    print("\nFirst two rows with units other than KG (display selection only):")
    print(df.loc[df["unit"].ne("KG"), columns].head(2).to_string(index=False))
    print("\nRaw schema:")
    print(df.dtypes.to_string())


if __name__ == "__main__":
    main()
