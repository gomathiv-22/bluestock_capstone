
from pathlib import Path
import pandas as pd

from sqlalchemy import create_engine, text, event


# ==========================================
# 1. PROJECT PATHS AND DATABASE CONNECTION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
SCHEMA_FILE = BASE_DIR / "sql" / "schema.sql"
DB_FILE = BASE_DIR / "bluestock_mf.db"

engine = create_engine(f"sqlite:///{DB_FILE}")


# Enable foreign key constraints
@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================

def load_csv(filename):
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    return pd.read_csv(file_path)


def prepare_dates(date_columns):

    all_dates = set()

    for df, column in date_columns:

        parsed_dates = pd.to_datetime(
            df[column],
            errors="coerce"
        )

        all_dates.update(
            parsed_dates.dropna().dt.strftime("%Y-%m-%d")
        )

    date_rows = []

    for value in sorted(all_dates):

        dt = pd.Timestamp(value)

        date_rows.append({
            "date_key": int(dt.strftime("%Y%m%d")),
            "full_date": value,
            "year": dt.year,
            "month": dt.month,
            "quarter": dt.quarter,
            "month_name": dt.strftime("%B")
        })

    return pd.DataFrame(date_rows)


def normalize_date(df, column):

    df[column] = pd.to_datetime(
        df[column],
        errors="raise"
    ).dt.strftime("%Y-%m-%d")

    return df


# ==========================================
# 3. MAIN DATABASE LOADING FUNCTION
# ==========================================

def main():

    print("Loading cleaned CSV datasets...")

    # Read all 10 cleaned datasets

    fund = load_csv("fund_master.csv")
    nav = load_csv("nav_history.csv")
    transactions = load_csv("investor_transactions.csv")
    performance = load_csv("scheme_performance.csv")
    aum = load_csv("aum_by_fund_house.csv")
    benchmark = load_csv("benchmark_indices.csv")
    holdings = load_csv("portfolio_holdings.csv")
    sip = load_csv("monthly_sip_inflows.csv")
    category = load_csv("category_inflows.csv")
    folios = load_csv("industry_folio_count.csv")

    # ======================================
    # 4. CREATE DATE DIMENSION
    # ======================================

    date_columns = [
        (nav, "date"),
        (transactions, "transaction_date"),
        (aum, "date"),
        (benchmark, "date"),
        (holdings, "portfolio_date"),
        (sip, "month"),
        (category, "month"),
        (folios, "month")
    ]

    dates = prepare_dates(date_columns)

    date_map = dict(
        zip(dates["full_date"], dates["date_key"])
    )

    print("Date dimension prepared:", len(dates), "dates")

    # ======================================
    # 5. CREATE TABLES AND LOAD DATA
    # ======================================

    with engine.begin() as conn:

        # Execute schema.sql

        schema = SCHEMA_FILE.read_text(encoding="utf-8")

        for statement in schema.split(";"):

            if statement.strip():
                conn.exec_driver_sql(statement)

        # Clear previous records in dependency order

        tables = [
            "fact_nav",
            "fact_transactions",
            "fact_performance",
            "fact_aum",
            "fact_benchmark_index",
            "fact_portfolio_holdings",
            "fact_monthly_sip",
            "fact_category_inflows",
            "fact_industry_folios",
            "dim_stock",
            "dim_benchmark",
            "dim_category",
            "dim_fund_house",
            "dim_date",
            "dim_fund"
        ]

        for table in tables:
            conn.exec_driver_sql(f"DELETE FROM {table}")

        # ==================================
        # 6. LOAD DIMENSION TABLES
        # ==================================

        print("Loading dimension tables...")

        # Dimension Fund

        fund.to_sql(
            "dim_fund",
            conn,
            if_exists="append",
            index=False
        )

        # Dimension Date

        dates.to_sql(
            "dim_date",
            conn,
            if_exists="append",
            index=False
        )

        # Dimension Fund House

        fund_houses = pd.DataFrame({
            "fund_house": sorted(
                fund["fund_house"].dropna().unique()
            )
        })

        fund_houses.to_sql(
            "dim_fund_house",
            conn,
            if_exists="append",
            index=False
        )

        # Dimension Benchmark

        benchmarks = pd.DataFrame({
            "index_name": sorted(
                benchmark["index_name"].dropna().unique()
            )
        })

        benchmarks.to_sql(
            "dim_benchmark",
            conn,
            if_exists="append",
            index=False
        )

        # Dimension Stock

        stocks = holdings[
            ["stock_symbol", "stock_name", "sector"]
        ].drop_duplicates(
            subset=["stock_symbol"],
            keep="first"
        )

        stocks.to_sql(
            "dim_stock",
            conn,
            if_exists="append",
            index=False
        )

        # Dimension Category

        categories = pd.DataFrame({
            "category": sorted(
                category["category"].dropna().unique()
            )
        })

        categories.to_sql(
            "dim_category",
            conn,
            if_exists="append",
            index=False
        )

        print("Dimension tables loaded successfully.")

        # ==================================
        # 7. LOAD FACT NAV
        # ==================================

        print("Loading NAV data...")

        nav = normalize_date(nav, "date")

        nav["date_key"] = nav["date"].map(date_map)

        nav_columns = [
            "amfi_code",
            "date_key",
            "nav"
        ]

        nav[nav_columns].to_sql(
            "fact_nav",
            conn,
            if_exists="append",
            index=False
        )

        # ==================================
        # 8. LOAD FACT TRANSACTIONS
        # ==================================

        print("Loading transaction data...")

        transactions = normalize_date(
            transactions,
            "transaction_date"
        )

        transactions["transaction_date_key"] = (
            transactions["transaction_date"].map(date_map)
        )

        transaction_columns = [
            "investor_id",
            "transaction_date_key",
            "amfi_code",
            "transaction_type",
            "amount_inr",
            "state",
            "city",
            "city_tier",
            "age_group",
            "gender",
            "annual_income_lakh",
            "payment_mode",
            "kyc_status"
        ]

        transactions[transaction_columns].to_sql(
            "fact_transactions",
            conn,
            if_exists="append",
            index=False
        )

        # ==================================
        # 9. LOAD FACT PERFORMANCE
        # ==================================

        print("Loading performance data...")

        performance_columns = [
            "amfi_code",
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
            "morningstar_rating",
            "risk_grade",
            "return_anomaly"
        ]

        performance[performance_columns].to_sql(
            "fact_performance",
            conn,
            if_exists="append",
            index=False
        )

        # ==================================
        # 10. LOAD FACT AUM
        # ==================================

        print("Loading AUM data...")

        aum = normalize_date(aum, "date")

        aum["date_key"] = aum["date"].map(date_map)

        house_map = {
            row["fund_house"]: row["fund_house_id"]
            for row in conn.execute(
                text(
                    "SELECT fund_house, fund_house_id "
                    "FROM dim_fund_house"
                )
            ).mappings()
        }

        aum["fund_house_id"] = aum["fund_house"].map(house_map)

        aum_columns = [
            "date_key",
            "fund_house_id",
            "aum_lakh_crore",
            "aum_crore",
            "num_schemes",
            "aum_consistent"
        ]

        aum[aum_columns].to_sql(
            "fact_aum",
            conn,
            if_exists="append",
            index=False
        )

        # ==================================
        # 11. LOAD FACT BENCHMARK INDEX
        # ==================================

        print("Loading benchmark index data...")

        benchmark = normalize_date(benchmark, "date")

        benchmark["date_key"] = benchmark["date"].map(date_map)

        benchmark_map = {
            row["index_name"]: row["benchmark_id"]
            for row in conn.execute(
                text(
                    "SELECT index_name, benchmark_id "
                    "FROM dim_benchmark"
                )
            ).mappings()
        }

        benchmark["benchmark_id"] = (
            benchmark["index_name"].map(benchmark_map)
        )

        benchmark_columns = [
            "date_key",
            "benchmark_id",
            "close_value"
        ]

        benchmark[benchmark_columns].to_sql(
            "fact_benchmark_index",
            conn,
            if_exists="append",
            index=False
        )

        # ==================================
        # 12. LOAD FACT PORTFOLIO HOLDINGS
        # ==================================

        print("Loading portfolio holdings...")

        holdings = normalize_date(
            holdings,
            "portfolio_date"
        )

        holdings["portfolio_date_key"] = (
            holdings["portfolio_date"].map(date_map)
        )

        holdings_columns = [
            "amfi_code",
            "stock_symbol",
            "portfolio_date_key",
            "weight_pct",
            "market_value_cr",
            "current_price_inr"
        ]

        holdings[holdings_columns].to_sql(
            "fact_portfolio_holdings",
            conn,
            if_exists="append",
            index=False
        )

        # ==================================
        # 13. LOAD FACT MONTHLY SIP
        # ==================================

        print("Loading monthly SIP data...")

        sip = normalize_date(sip, "month")

        sip["date_key"] = sip["month"].map(date_map)

        sip_columns = [
            "date_key",
            "sip_inflow_crore",
            "active_sip_accounts_crore",
            "new_sip_accounts_lakh",
            "sip_aum_lakh_crore",
            "yoy_growth_pct"
        ]

        sip[sip_columns].to_sql(
            "fact_monthly_sip",
            conn,
            if_exists="append",
            index=False
        )

        # ==================================
        # 14. LOAD FACT CATEGORY INFLOWS
        # ==================================

        print("Loading category inflows...")

        category = normalize_date(category, "month")

        category["date_key"] = category["month"].map(date_map)

        category_map = {
            row["category"]: row["category_id"]
            for row in conn.execute(
                text(
                    "SELECT category, category_id "
                    "FROM dim_category"
                )
            ).mappings()
        }

        category["category_id"] = (
            category["category"].map(category_map)
        )

        category_columns = [
            "date_key",
            "category_id",
            "net_inflow_crore"
        ]

        category[category_columns].to_sql(
            "fact_category_inflows",
            conn,
            if_exists="append",
            index=False
        )

        # ==================================
        # 15. LOAD FACT INDUSTRY FOLIOS
        # ==================================

        print("Loading industry folio data...")

        folios = normalize_date(folios, "month")

        folios["date_key"] = folios["month"].map(date_map)

        folio_columns = [
            "date_key",
            "total_folios_crore",
            "equity_folios_crore",
            "debt_folios_crore",
            "hybrid_folios_crore",
            "others_folios_crore"
        ]

        folios[folio_columns].to_sql(
            "fact_industry_folios",
            conn,
            if_exists="append",
            index=False
        )

    # ======================================
    # 16. VERIFY DATABASE
    # ======================================

    print("\nDATABASE LOADING COMPLETED!")

    tables_to_check = [
        "dim_fund",
        "dim_date",
        "dim_fund_house",
        "dim_benchmark",
        "dim_stock",
        "dim_category",
        "fact_nav",
        "fact_transactions",
        "fact_performance",
        "fact_aum",
        "fact_benchmark_index",
        "fact_portfolio_holdings",
        "fact_monthly_sip",
        "fact_category_inflows",
        "fact_industry_folios"
    ]

    with engine.connect() as conn:

        print("\nDATABASE ROW COUNTS")

        for table in tables_to_check:

            count = conn.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            ).scalar()

            print(f"{table}: {count}")

        # Foreign key validation

        violations = conn.exec_driver_sql(
            "PRAGMA foreign_key_check"
        ).fetchall()

        print("\nForeign Key Violations:", len(violations))

        if violations:
            print(violations)

    print("\nDatabase saved at:", DB_FILE)

    engine.dispose()


# ==========================================
# 17. RUN PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
