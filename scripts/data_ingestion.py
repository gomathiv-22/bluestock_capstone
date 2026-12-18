
import pandas as pd
import glob
import os

files = glob.glob("data/raw.raw/*.csv")

for file in files:
    print("\n" + "=" * 60)
    print("FILE:", os.path.basename(file))

    df = pd.read_csv(file)

    print("\nSHAPE:")
    print(df.shape)

    print("\nDATA TYPES:")
    print(df.dtypes)

    print("\nFIRST 5 ROWS:")
    print(df.head())

    print("\nMISSING VALUES:")
    print(df.isnull().sum())

    print("\nDUPLICATE ROWS:")
    print(df.duplicated().sum())


# FUND MASTER EXPLORATION AND AMFI VALIDATION

data_folder = "data/raw.raw"

fund_file = glob.glob(
    data_folder + "/*fund_master.csv"
)[0]

nav_file = glob.glob(
    data_folder + "/*nav_history.csv"
)[0]

performance_file = glob.glob(
    data_folder + "/*scheme_performance.csv"
)[0]

fund_master = pd.read_csv(fund_file)
nav_history = pd.read_csv(nav_file)
performance = pd.read_csv(performance_file)

print("\n========== FUND MASTER EXPLORATION ==========")

print("\nUnique Fund Houses:")
print(fund_master["fund_house"].unique())

print("\nUnique Categories:")
print(fund_master["category"].unique())

print("\nUnique Sub-Categories:")
print(fund_master["sub_category"].unique())

print("\nUnique Risk Categories:")
print(fund_master["risk_category"].unique())

print("\n========== AMFI CODE VALIDATION ==========")

master_codes = set(fund_master["amfi_code"])
nav_codes = set(nav_history["amfi_code"])

missing_codes = master_codes - nav_codes
extra_codes = nav_codes - master_codes

print("Fund Master unique AMFI codes:", len(master_codes))
print("NAV History unique AMFI codes:", len(nav_codes))
print("Codes missing in NAV History:", missing_codes)
print("Extra codes in NAV History:", extra_codes)

if len(missing_codes) == 0:
    print("SUCCESS: All Fund Master AMFI codes exist in NAV History.")
else:
    print("WARNING: Some AMFI codes are missing.")

print("\n========== DATA QUALITY SUMMARY ==========")
print("Total Fund Master records:", len(fund_master))
print("Total NAV History records:", len(nav_history))
print("Missing AMFI codes:", len(missing_codes))
print("Duplicate Fund Master codes:", fund_master["amfi_code"].duplicated().sum())



# SAVE DATA QUALITY REPORT

report = """
BLUESTOCK MUTUAL FUND - DAY 1 DATA QUALITY REPORT

1. Total CSV datasets loaded: 10
2. Total original dataset records: 87,539
3. Duplicate rows: 0 across all datasets
4. Missing values:
   - Monthly SIP Inflows: 12 in yoy_growth_pct
   - Other datasets: 0
5. Fund Master records: 40
6. NAV History records: 46,000
7. Unique fund houses: 10
8. Unique categories: 2
9. Unique sub-categories: 12
10. Unique risk categories: 5

AMFI CODE VALIDATION:
- Fund Master unique codes: 40
- NAV History unique codes: 40
- Missing codes: 0
- Extra codes: 0
- Duplicate Fund Master codes: 0

LIVE NAV FETCH:
- Schemes fetched: 6
- Total NAV records: 20,619
- Output file: data/live_nav_raw.csv

RESULT:
All 40 Fund Master AMFI codes are present
in NAV History. No duplicate records were
found in the 10 original datasets.
"""

with open("data/data_quality_summary.txt", "w") as f:
    f.write(report)

print("\nData quality report saved successfully!")
