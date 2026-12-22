
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw.raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load original dataset
files = list(RAW_DIR.rglob("*06_industry_folio_count.csv"))

if not files:
    raise FileNotFoundError("Industry folio dataset not found!")

df = pd.read_csv(files[0])

print("Original shape:", df.shape)

# Convert month to datetime
df["month"] = pd.to_datetime(
    df["month"],
    format="%Y-%m",
    errors="coerce"
)

# Convert numeric columns
numeric_cols = [
    "total_folios_crore",
    "equity_folios_crore",
    "debt_folios_crore",
    "hybrid_folios_crore",
    "others_folios_crore"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove exact duplicates
df = df.drop_duplicates()

# Remove missing mandatory values
df = df.dropna(subset=["month"] + numeric_cols)

# Validate non-negative values
for col in numeric_cols:
    df = df[df[col] >= 0]

# Sort by month
df = df.sort_values("month")

# Save cleaned dataset
output_file = PROCESSED_DIR / "industry_folio_count.csv"

df.to_csv(output_file, index=False)

print("\nINDUSTRY FOLIO CLEANING COMPLETED")
print("Final shape:", df.shape)

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate rows:", df.duplicated().sum())

print("\nFolio summary:")
print(df[numeric_cols].describe())

print("\nSaved to:", output_file)
