
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw.raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
files = list(RAW_DIR.rglob("*10_benchmark_indices.csv"))

if not files:
    raise FileNotFoundError("Benchmark dataset not found!")

df = pd.read_csv(files[0])

print("Original shape:", df.shape)

# Convert columns
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["close_value"] = pd.to_numeric(
    df["close_value"], errors="coerce"
)

df["index_name"] = (
    df["index_name"].astype("string").str.strip()
)

# Remove exact duplicates
df = df.drop_duplicates()

# Remove invalid records
df = df.dropna(
    subset=["date", "index_name", "close_value"]
)

df = df[df["close_value"] > 0]

# Sort records
df = df.sort_values(
    by=["index_name", "date"]
)

# Save cleaned dataset
output_file = PROCESSED_DIR / "benchmark_indices.csv"
df.to_csv(output_file, index=False)

print("\nBENCHMARK CLEANING COMPLETED")
print("Final shape:", df.shape)

print("\nIndex names:")
print(df["index_name"].value_counts())

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate rows:", df.duplicated().sum())

print("\nSaved to:", output_file)
