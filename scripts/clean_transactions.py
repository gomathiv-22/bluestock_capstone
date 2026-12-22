
import pandas as pd
from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw.raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Find and load original dataset
files = list(RAW_DIR.rglob("*08_investor_transactions.csv"))

if not files:
    raise FileNotFoundError("Investor transactions CSV not found!")

df = pd.read_csv(files[0])

print("Original shape:", df.shape)

# Standardise transaction types
type_mapping = {
    "SIP": "SIP",
    "LUMPSUM": "Lumpsum",
    "REDEMPTION": "Redemption"
}

df["transaction_type"] = (
    df["transaction_type"]
    .astype("string")
    .str.strip()
    .str.upper()
    .map(type_mapping)
)

# Convert dates
df["transaction_date"] = pd.to_datetime(
    df["transaction_date"],
    errors="coerce"
)

# Convert amount to numeric
df["amount_inr"] = pd.to_numeric(
    df["amount_inr"],
    errors="coerce"
)

# Standardise KYC status
df["kyc_status"] = (
    df["kyc_status"]
    .astype("string")
    .str.strip()
    .str.title()
)

# Validate records
valid_types = ["SIP", "Lumpsum", "Redemption"]
valid_kyc = ["Verified", "Pending"]

df = df.dropna(subset=[
    "investor_id",
    "transaction_date",
    "amfi_code",
    "transaction_type",
    "amount_inr",
    "kyc_status"
])

df = df[df["transaction_type"].isin(valid_types)]
df = df[df["amount_inr"] > 0]
df = df[df["kyc_status"].isin(valid_kyc)]

# Remove exact duplicate rows
df = df.drop_duplicates()

# Save cleaned data
output_file = PROCESSED_DIR / "investor_transactions.csv"
df.to_csv(output_file, index=False)

print("\nTRANSACTION CLEANING COMPLETED")
print("Final shape:", df.shape)
print("\nTransaction types:")
print(df["transaction_type"].value_counts())
print("\nKYC status:")
print(df["kyc_status"].value_counts())
print("\nMissing values:")
print(df.isnull().sum())
print("\nSaved to:", output_file)
