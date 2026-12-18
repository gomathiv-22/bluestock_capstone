
import requests
import pandas as pd
import os

schemes = {
    "HDFC Top 100 Direct": 125497,
    "SBI Bluechip": 119551,
    "ICICI Bluechip": 120503,
    "Nippon Large Cap": 118632,
    "Axis Bluechip": 119092,
    "Kotak Bluechip": 120841
}

all_nav = []

for scheme_name, scheme_code in schemes.items():

    url = f"https://api.mfapi.in/mf/{scheme_code}"

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        data = response.json()

        nav_data = pd.DataFrame(data["data"])

        nav_data["scheme_name"] = scheme_name
        nav_data["scheme_code"] = scheme_code

        all_nav.append(nav_data)

        print(f"\nFetched: {scheme_name}")
        print(nav_data.head())

    except Exception as e:
        print(f"Error fetching {scheme_name}: {e}")

if all_nav:
    combined = pd.concat(all_nav, ignore_index=True)

    os.makedirs("data", exist_ok=True)

    combined.to_csv(
        "data/live_nav_raw.csv",
        index=False
    )

    print("\nTotal NAV records:", len(combined))
    print("Saved to data/live_nav_raw.csv")
else:
    print("No NAV data fetched.")
