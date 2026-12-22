
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw.raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load original dataset
files = list(RAW_DIR.rglob("*05_category_inflows.csv"))

if not files:
    raise FileNotFoundError("Category inflows dataset not found!")

df = pd.read_csv(files[0])

print("Original shape:", df.shape)

# Convert month
df["month"] = pd.to_datetime(
    df["month"],
    format="%Y-%m",
    errors="coerce"
)

# Convert net inflow to numeric
df["net_inflow_crore"] = pd.to_numeric(
    df["net_inflow_crore"],
    errors="coerce"
)

# Standardise category names
df["category"] = (
    df["category"].astype("string").str.strip()
)

# Remove exact duplicates
df = df.drop_duplicates()

# Remove records with missing mandatory values
df = df.dropna(
    subset=["month", "category", "net_inflow_crore"]
)

# Sort records
df = df.sort_values(
    by=["month", "category"]
)

# Save cleaned dataset
output_file = PROCESSED_DIR / "category_inflows.csv"

df.to_csv(output_file, index=False)

print("\nCATEGORY INFLOWS CLEANING COMPLETED")
print("Final shape:", df.shape)

print("\nCategories:")
print(df["category"].value_counts())

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate rows:", df.duplicated().sum())

print("\nNet inflow summary:")
print(df["net_inflow_crore"].describe())

print("\nSaved to:", output_file)
