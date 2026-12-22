
import pandas as pd
from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw.raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load original dataset
files = list(RAW_DIR.rglob("*01_fund_master.csv"))

if not files:
    raise FileNotFoundError("Fund master CSV not found!")

df = pd.read_csv(files[0])

print("Original shape:", df.shape)

# Convert numeric columns
numeric_cols = [
    "amfi_code",
    "expense_ratio_pct",
    "exit_load_pct",
    "min_sip_amount",
    "min_lumpsum_amount"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Convert launch date
df["launch_date"] = pd.to_datetime(
    df["launch_date"],
    errors="coerce"
)

# Remove exact duplicates
df = df.drop_duplicates()

# Remove duplicate AMFI codes
df = df.drop_duplicates(
    subset=["amfi_code"],
    keep="first"
)

# Validate mandatory fields
df = df.dropna(subset=[
    "amfi_code",
    "fund_house",
    "scheme_name",
    "category",
    "launch_date",
    "risk_category"
])

# Validate numerical values
df = df[
    (df["amfi_code"] > 0) &
    (df["expense_ratio_pct"] >= 0) &
    (df["exit_load_pct"] >= 0) &
    (df["min_sip_amount"] >= 0) &
    (df["min_lumpsum_amount"] >= 0)
]

# Standardise text fields
text_cols = [
    "fund_house",
    "scheme_name",
    "category",
    "sub_category",
    "plan",
    "benchmark",
    "fund_manager",
    "risk_category"
]

for col in text_cols:
    df[col] = df[col].astype("string").str.strip()

# Sort by AMFI code
df = df.sort_values("amfi_code")

# Save cleaned dataset
output_file = PROCESSED_DIR / "fund_master.csv"
df.to_csv(output_file, index=False)

print("\nFUND MASTER CLEANING COMPLETED")
print("Final shape:", df.shape)
print("\nFund houses:")
print(df["fund_house"].value_counts())
print("\nCategories:")
print(df["category"].value_counts())
print("\nRisk categories:")
print(df["risk_category"].value_counts())
print("\nMissing values:")
print(df.isnull().sum())
print("\nDuplicate AMFI codes:",
      df["amfi_code"].duplicated().sum())
print("\nSaved to:", output_file)
