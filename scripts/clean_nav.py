
import pandas as pd
from pathlib import Path

# Locate project directories
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw.raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Find NAV history file
files = list(RAW_DIR.rglob("*02_nav_history.csv"))

if not files:
    raise FileNotFoundError("NAV history CSV not found!")

# Load original dataset
df = pd.read_csv(files[0])

print("Original shape:", df.shape)

# Convert columns
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

# Remove records with invalid scheme codes or dates
df = df.dropna(subset=["amfi_code", "date"])

# Sort by scheme and date
df = df.sort_values(["amfi_code", "date"])

# Remove duplicate scheme-date combinations
df = df.drop_duplicates(
    subset=["amfi_code", "date"],
    keep="last"
)

# Forward-fill missing NAV within each scheme
df["nav"] = df.groupby("amfi_code")["nav"].ffill()

# Keep only valid positive NAV values
df = df.dropna(subset=["nav"])
df = df[df["nav"] > 0]

# Save cleaned dataset
output_file = PROCESSED_DIR / "nav_history.csv"
df.to_csv(output_file, index=False)

print("\nNAV CLEANING COMPLETED")
print("Final shape:", df.shape)
print("Missing values:\n", df.isnull().sum())
print("Duplicate scheme-date records:",
      df.duplicated(subset=["amfi_code", "date"]).sum())
print("Invalid NAV values:", (df["nav"] <= 0).sum())
print("Saved to:", output_file)
