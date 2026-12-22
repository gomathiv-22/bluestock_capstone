
PRAGMA foreign_keys = ON;

-- =====================================
-- 1. DIMENSION TABLES
-- =====================================

CREATE TABLE IF NOT EXISTS dim_fund (
    amfi_code INTEGER PRIMARY KEY,
    fund_house TEXT NOT NULL,
    scheme_name TEXT NOT NULL,
    category TEXT,
    sub_category TEXT,
    plan TEXT,
    launch_date TEXT,
    benchmark TEXT,
    expense_ratio_pct REAL,
    exit_load_pct REAL,
    min_sip_amount REAL,
    min_lumpsum_amount REAL,
    fund_manager TEXT,
    risk_category TEXT,
    sebi_category_code TEXT
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date TEXT NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month_name TEXT
);

CREATE TABLE IF NOT EXISTS dim_fund_house (
    fund_house_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_house TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_benchmark (
    benchmark_id INTEGER PRIMARY KEY AUTOINCREMENT,
    index_name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_stock (
    stock_symbol TEXT PRIMARY KEY,
    stock_name TEXT NOT NULL,
    sector TEXT
);

CREATE TABLE IF NOT EXISTS dim_category (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL UNIQUE
);

-- =====================================
-- 2. MAIN FACT TABLES
-- =====================================

CREATE TABLE IF NOT EXISTS fact_nav (
    amfi_code INTEGER NOT NULL,
    date_key INTEGER NOT NULL,
    nav REAL NOT NULL CHECK(nav > 0),

    PRIMARY KEY (amfi_code, date_key),

    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)
);

CREATE TABLE IF NOT EXISTS fact_transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id TEXT,
    transaction_date_key INTEGER NOT NULL,
    amfi_code INTEGER NOT NULL,
    transaction_type TEXT NOT NULL,
    amount_inr REAL NOT NULL CHECK(amount_inr > 0),
    state TEXT,
    city TEXT,
    city_tier TEXT,
    age_group TEXT,
    gender TEXT,
    annual_income_lakh REAL,
    payment_mode TEXT,
    kyc_status TEXT,

    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),

    FOREIGN KEY (transaction_date_key)
        REFERENCES dim_date(date_key)
);

CREATE TABLE IF NOT EXISTS fact_performance (
    amfi_code INTEGER PRIMARY KEY,
    return_1yr_pct REAL,
    return_3yr_pct REAL,
    return_5yr_pct REAL,
    benchmark_3yr_pct REAL,
    alpha REAL,
    beta REAL,
    sharpe_ratio REAL,
    sortino_ratio REAL,
    std_dev_ann_pct REAL,
    max_drawdown_pct REAL,
    aum_crore REAL,
    expense_ratio_pct REAL,
    morningstar_rating REAL,
    risk_grade TEXT,
    return_anomaly INTEGER,

    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code)
);

CREATE TABLE IF NOT EXISTS fact_aum (
    date_key INTEGER NOT NULL,
    fund_house_id INTEGER NOT NULL,
    aum_lakh_crore REAL,
    aum_crore REAL,
    num_schemes INTEGER,
    aum_consistent INTEGER,

    PRIMARY KEY (date_key, fund_house_id),

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key),

    FOREIGN KEY (fund_house_id)
        REFERENCES dim_fund_house(fund_house_id)
);

-- =====================================
-- 3. SUPPORTING FACT TABLES
-- =====================================

CREATE TABLE IF NOT EXISTS fact_benchmark_index (
    date_key INTEGER NOT NULL,
    benchmark_id INTEGER NOT NULL,
    close_value REAL NOT NULL,

    PRIMARY KEY (date_key, benchmark_id),

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key),

    FOREIGN KEY (benchmark_id)
        REFERENCES dim_benchmark(benchmark_id)
);

CREATE TABLE IF NOT EXISTS fact_portfolio_holdings (
    amfi_code INTEGER NOT NULL,
    stock_symbol TEXT NOT NULL,
    portfolio_date_key INTEGER NOT NULL,
    weight_pct REAL,
    market_value_cr REAL,
    current_price_inr REAL,

    PRIMARY KEY (
        amfi_code,
        stock_symbol,
        portfolio_date_key
    ),

    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),

    FOREIGN KEY (stock_symbol)
        REFERENCES dim_stock(stock_symbol),

    FOREIGN KEY (portfolio_date_key)
        REFERENCES dim_date(date_key)
);

CREATE TABLE IF NOT EXISTS fact_monthly_sip (
    date_key INTEGER PRIMARY KEY,
    sip_inflow_crore REAL,
    active_sip_accounts_crore REAL,
    new_sip_accounts_lakh REAL,
    sip_aum_lakh_crore REAL,
    yoy_growth_pct REAL,

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)
);

CREATE TABLE IF NOT EXISTS fact_category_inflows (
    date_key INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    net_inflow_crore REAL,

    PRIMARY KEY (date_key, category_id),

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key),

    FOREIGN KEY (category_id)
        REFERENCES dim_category(category_id)
);

CREATE TABLE IF NOT EXISTS fact_industry_folios (
    date_key INTEGER PRIMARY KEY,
    total_folios_crore REAL,
    equity_folios_crore REAL,
    debt_folios_crore REAL,
    hybrid_folios_crore REAL,
    others_folios_crore REAL,

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)
);

-- =====================================
-- 4. INDEXES FOR QUERY PERFORMANCE
-- =====================================

CREATE INDEX IF NOT EXISTS idx_nav_date
ON fact_nav(date_key);

CREATE INDEX IF NOT EXISTS idx_transactions_fund
ON fact_transactions(amfi_code);

CREATE INDEX IF NOT EXISTS idx_transactions_date
ON fact_transactions(transaction_date_key);

CREATE INDEX IF NOT EXISTS idx_aum_date
ON fact_aum(date_key);

CREATE INDEX IF NOT EXISTS idx_performance_fund
ON fact_performance(amfi_code);
