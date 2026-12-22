
import pandas as pd
from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw.raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load original dataset
files = list(RAW_DIR.rglob("*07_scheme_performance.csv"))

if not files:
    raise FileNotFoundError("Scheme performance CSV not found!")

df = pd.read_csv(files[0])

print("Original shape:", df.shape)

# Numeric columns
numeric_cols = [
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct",
    "alpha",
    "beta",
    "sharpe_ratio",
    "sortino_ratio",
    "std_dev_ann_pct",
    "max_drawdown_pct",
    "aum_crore",
    "expense_ratio_pct",
    "morningstar_rating"
]

# Convert all numerical columns
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove exact duplicates
df = df.drop_duplicates()

# Identify invalid numerical records
df = df.dropna(subset=numeric_cols)

# Validate expense ratio
df = df[
    (df["expense_ratio_pct"] >= 0.1) &
    (df["expense_ratio_pct"] <= 2.5)
]

# Flag unusual return values for review
df["return_anomaly"] = (
    (df["return_1yr_pct"] < -100) |
    (df["return_1yr_pct"] > 100) |
    (df["return_3yr_pct"] < -100) |
    (df["return_3yr_pct"] > 100) |
    (df["return_5yr_pct"] < -100) |
    (df["return_5yr_pct"] > 100)
)

# Save cleaned data
output_file = PROCESSED_DIR / "scheme_performance.csv"
df.to_csv(output_file, index=False)

print("\nSCHEME PERFORMANCE CLEANING COMPLETED")
print("Final shape:", df.shape)
print("\nExpense ratio range:")
print(df["expense_ratio_pct"].min(),
      "to", df["expense_ratio_pct"].max())

print("\nAnomalies flagged:",
      df["return_anomaly"].sum())

print("\nMissing values:")
print(df.isnull().sum())

print("\nSaved to:", output_file)
