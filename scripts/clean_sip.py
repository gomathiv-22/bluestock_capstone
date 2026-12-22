
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw.raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
files = list(RAW_DIR.rglob("*04_monthly_sip_inflows.csv"))

if not files:
    raise FileNotFoundError("Monthly SIP dataset not found!")

df = pd.read_csv(files[0])

print("Original shape:", df.shape)

# Convert month into datetime
df["month"] = pd.to_datetime(
    df["month"],
    format="%Y-%m",
    errors="coerce"
)

# Convert numeric columns
numeric_cols = [
    "sip_inflow_crore",
    "active_sip_accounts_crore",
    "new_sip_accounts_lakh",
    "sip_aum_lakh_crore",
    "yoy_growth_pct"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove exact duplicates
df = df.drop_duplicates()

# Validate mandatory columns
mandatory_cols = [
    "month",
    "sip_inflow_crore",
    "active_sip_accounts_crore",
    "new_sip_accounts_lakh",
    "sip_aum_lakh_crore"
]

df = df.dropna(subset=mandatory_cols)

# Validate non-negative values
positive_cols = [
    "sip_inflow_crore",
    "active_sip_accounts_crore",
    "new_sip_accounts_lakh",
    "sip_aum_lakh_crore"
]

for col in positive_cols:
    df = df[df[col] >= 0]

# Sort by month
df = df.sort_values("month")

# Keep missing YoY growth values as NaN
# They may be unavailable for the first 12 months.

# Save cleaned dataset
output_file = PROCESSED_DIR / "monthly_sip_inflows.csv"

df.to_csv(output_file, index=False)

print("\nMONTHLY SIP CLEANING COMPLETED")
print("Final shape:", df.shape)

print("\nMissing values:")
print(df.isnull().sum())

print("\nYoY growth summary:")
print(df["yoy_growth_pct"].describe())

print("\nDuplicate rows:", df.duplicated().sum())

print("\nSaved to:", output_file)
