
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw.raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load original dataset
files = list(RAW_DIR.rglob("*03_aum_by_fund_house.csv"))

if not files:
    raise FileNotFoundError("AUM dataset not found!")

df = pd.read_csv(files[0])

print("Original shape:", df.shape)

# Convert date
df["date"] = pd.to_datetime(
    df["date"], errors="coerce"
)

# Convert numeric columns
numeric_cols = [
    "aum_lakh_crore",
    "aum_crore",
    "num_schemes"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Standardise fund house names
df["fund_house"] = (
    df["fund_house"].astype("string").str.strip()
)

# Remove exact duplicates
df = df.drop_duplicates()

# Remove invalid mandatory records
df = df.dropna(subset=[
    "date",
    "fund_house",
    "aum_lakh_crore",
    "aum_crore",
    "num_schemes"
])

# Validate numerical values
df = df[
    (df["aum_lakh_crore"] > 0) &
    (df["aum_crore"] > 0) &
    (df["num_schemes"] > 0)
]

# Check AUM unit consistency:
# 1 lakh crore = 100,000 crore
df["aum_consistent"] = (
    (df["aum_lakh_crore"] * 100000 - df["aum_crore"])
    .abs() < 0.01
)

# Sort records
df = df.sort_values(
    by=["fund_house", "date"]
)

# Save cleaned dataset
output_file = PROCESSED_DIR / "aum_by_fund_house.csv"

df.to_csv(output_file, index=False)

print("\nAUM CLEANING COMPLETED")
print("Final shape:", df.shape)

print("\nFund houses:")
print(df["fund_house"].value_counts())

print("\nAUM consistency:")
print(df["aum_consistent"].value_counts())

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate rows:", df.duplicated().sum())

print("\nSaved to:", output_file)
