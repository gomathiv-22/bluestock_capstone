
import pandas as pd
from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw.raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load original dataset
files = list(RAW_DIR.rglob("*09_portfolio_holdings.csv"))

if not files:
    raise FileNotFoundError("Portfolio holdings CSV not found!")

df = pd.read_csv(files[0])

print("Original shape:", df.shape)

# Convert numeric columns
numeric_cols = [
    "amfi_code",
    "weight_pct",
    "market_value_cr",
    "current_price_inr"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Convert portfolio date
df["portfolio_date"] = pd.to_datetime(
    df["portfolio_date"],
    errors="coerce"
)

# Standardise text columns
text_cols = [
    "stock_symbol",
    "stock_name",
    "sector"
]

for col in text_cols:
    df[col] = df[col].astype("string").str.strip()

# Remove exact duplicate rows
df = df.drop_duplicates()

# Validate mandatory fields
df = df.dropna(subset=[
    "amfi_code",
    "stock_symbol",
    "stock_name",
    "sector",
    "weight_pct",
    "market_value_cr",
    "current_price_inr",
    "portfolio_date"
])

# Validate numeric values
df = df[
    (df["amfi_code"] > 0) &
    (df["weight_pct"] > 0) &
    (df["weight_pct"] <= 100) &
    (df["market_value_cr"] > 0) &
    (df["current_price_inr"] > 0)
]

# Sort records
df = df.sort_values(
    by=["amfi_code", "portfolio_date", "stock_symbol"]
)

# Save cleaned dataset
output_file = PROCESSED_DIR / "portfolio_holdings.csv"

df.to_csv(output_file, index=False)

print("\nPORTFOLIO HOLDINGS CLEANING COMPLETED")
print("Final shape:", df.shape)

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate rows:", df.duplicated().sum())

print("\nWeight percentage summary:")
print(df["weight_pct"].describe())

print("\nSaved to:", output_file)
