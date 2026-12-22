# Bluestock Mutual Fund Analytics – Data Dictionary

## 1. Project Overview

The Bluestock Mutual Fund Analytics project analyzes mutual fund schemes, NAV history, investor transactions, fund performance, AUM, SIP inflows, portfolio holdings, and benchmark indices.

This document describes the datasets, columns, data types, and business definitions used in the project.

## 2. Dataset Summary

| Dataset | Records | Description |
|---|---:|---|
| fund_master | 40 | Mutual fund scheme information |
| nav_history | 46,000 | Historical NAV records |
| investor_transactions | 32,778 | Investor transaction details |
| scheme_performance | 40 | Fund performance metrics |
| aum_by_fund_house | 90 | Fund-house AUM details |
| monthly_sip_inflows | 48 | Monthly SIP statistics |
| category_inflows | 144 | Category-wise net inflows |
| industry_folio_count | 21 | Industry folio statistics |
| portfolio_holdings | 322 | Mutual fund stock holdings |
| benchmark_indices | 8,050 | Benchmark index history |

## 3. Dataset Column Definitions

### 3.1 Fund Master

| Column | Data Type | Description |
|---|---|---|
| amfi_code | INTEGER | Unique scheme identifier |
| fund_house | TEXT | Mutual fund company |
| scheme_name | TEXT | Scheme name |
| category | TEXT | Fund category |
| sub_category | TEXT | Fund subcategory |
| plan | TEXT | Direct or Regular plan |
| launch_date | DATE | Scheme launch date |
| benchmark | TEXT | Benchmark index |
| expense_ratio_pct | REAL | Expense ratio percentage |
| exit_load_pct | REAL | Exit load percentage |
| min_sip_amount | REAL | Minimum SIP amount |
| min_lumpsum_amount | REAL | Minimum lump-sum amount |
| fund_manager | TEXT | Fund manager name |
| risk_category | TEXT | Risk classification |
| sebi_category_code | TEXT | SEBI category code |

### 3.2 NAV History

| Column | Data Type | Description |
|---|---|---|
| amfi_code | INTEGER | Mutual fund scheme identifier |
| date | DATE | NAV observation date |
| nav | REAL | Net Asset Value |

### 3.3 Investor Transactions

| Column | Data Type | Description |
|---|---|---|
| investor_id | TEXT | Investor identifier |
| transaction_date | DATE | Transaction date |
| amfi_code | INTEGER | Mutual fund scheme identifier |
| transaction_type | TEXT | SIP, Lumpsum, or Redemption |
| amount_inr | REAL | Transaction amount in INR |
| state | TEXT | Investor state |
| city | TEXT | Investor city |
| city_tier | TEXT | City classification |
| age_group | TEXT | Investor age group |
| gender | TEXT | Investor gender |
| annual_income_lakh | REAL | Annual income in lakhs |
| payment_mode | TEXT | Payment method |
| kyc_status | TEXT | KYC verification status |

### 3.4 Scheme Performance

| Column | Data Type | Description |
|---|---|---|
| amfi_code | INTEGER | Scheme identifier |
| scheme_name | TEXT | Scheme name |
| fund_house | TEXT | Fund house |
| category | TEXT | Fund category |
| plan | TEXT | Investment plan |
| return_1yr_pct | REAL | One-year return |
| return_3yr_pct | REAL | Three-year return |
| return_5yr_pct | REAL | Five-year return |
| benchmark_3yr_pct | REAL | Benchmark three-year return |
| alpha | REAL | Excess return measure |
| beta | REAL | Market sensitivity |
| sharpe_ratio | REAL | Risk-adjusted return |
| sortino_ratio | REAL | Downside-risk-adjusted return |
| std_dev_ann_pct | REAL | Annualized standard deviation |
| max_drawdown_pct | REAL | Maximum drawdown |
| aum_crore | REAL | Assets under management in crore |
| expense_ratio_pct | REAL | Expense ratio |
| morningstar_rating | REAL | Fund rating |
| risk_grade | TEXT | Risk grade |

### 3.5 AUM by Fund House

| Column | Data Type | Description |
|---|---|---|
| date | DATE | Observation date |
| fund_house | TEXT | Fund house |
| aum_lakh_crore | REAL | AUM in lakh crore |
| aum_crore | REAL | AUM in crore |
| num_schemes | INTEGER | Number of schemes |
| aum_consistent | BOOLEAN | AUM consistency validation |

### 3.6 Monthly SIP Inflows

| Column | Data Type | Description |
|---|---|---|
| month | DATE | Reporting month |
| sip_inflow_crore | REAL | SIP inflow in crore |
| active_sip_accounts_crore | REAL | Active SIP accounts in crore |
| new_sip_accounts_lakh | REAL | New SIP accounts in lakh |
| sip_aum_lakh_crore | REAL | SIP AUM in lakh crore |
| yoy_growth_pct | REAL | Year-over-year growth percentage |

### 3.7 Category Inflows

| Column | Data Type | Description |
|---|---|---|
| month | DATE | Reporting month |
| category | TEXT | Mutual fund category |
| net_inflow_crore | REAL | Net inflow in crore |

### 3.8 Industry Folio Count

| Column | Data Type | Description |
|---|---|---|
| month | DATE | Reporting month |
| total_folios_crore | REAL | Total folios in crore |
| equity_folios_crore | REAL | Equity folios in crore |
| debt_folios_crore | REAL | Debt folios in crore |
| hybrid_folios_crore | REAL | Hybrid folios in crore |
| others_folios_crore | REAL | Other folios in crore |

### 3.9 Portfolio Holdings

| Column | Data Type | Description |
|---|---|---|
| amfi_code | INTEGER | Scheme identifier |
| stock_symbol | TEXT | Stock ticker symbol |
| stock_name | TEXT | Stock name |
| sector | TEXT | Industry sector |
| weight_pct | REAL | Portfolio weight percentage |
| market_value_cr | REAL | Market value in crore |
| current_price_inr | REAL | Current stock price |
| portfolio_date | DATE | Portfolio reporting date |

### 3.10 Benchmark Indices

| Column | Data Type | Description |
|---|---|---|
| date | DATE | Index observation date |
| index_name | TEXT | Benchmark index name |
| close_value | REAL | Closing index value |

## 4. Database Schema

Database Name: bluestock_mf.db

Database Technology: SQLite

Data Loading Tools: Python, Pandas, SQLAlchemy.

The database contains:

- 6 Dimension tables.
- 9 Fact tables.
- Primary key and foreign key relationships.
- Date dimension for time-based analysis.
- Indexes for query performance.

## 5. Data Quality Checks

- Duplicate NAV records checked.
- Missing and invalid values checked.
- AMFI codes validated against fund_master.
- Transaction types standardized.
- AUM consistency validated.
- Foreign key violations: 0.

## 6. Project Deliverables

1. Ten cleaned datasets.
2. Data cleaning Python scripts.
3. SQLite database.
4. Database schema SQL file.
5. Ten analytical SQL queries.
6. Data dictionary documentation.