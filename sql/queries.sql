```sql
-- ============================================
-- BLUESTOCK MUTUAL FUND ANALYTICS
-- DAY 2: 10 ANALYTICAL SQL QUERIES
-- ============================================

-- 1. Top 5 funds by AUM
SELECT
    df.scheme_name,
    df.fund_house,
    fp.aum_crore
FROM fact_performance fp
JOIN dim_fund df
    ON fp.amfi_code = df.amfi_code
ORDER BY fp.aum_crore DESC
LIMIT 5;


-- 2. Average NAV per month
SELECT
    dd.year,
    dd.month,
    dd.month_name,
    ROUND(AVG(fn.nav), 2) AS average_nav
FROM fact_nav fn
JOIN dim_date dd
    ON fn.date_key = dd.date_key
GROUP BY dd.year, dd.month, dd.month_name
ORDER BY dd.year, dd.month;


-- 3. Monthly SIP inflow and YoY growth
SELECT
    dd.year,
    dd.month,
    fms.sip_inflow_crore,
    fms.yoy_growth_pct
FROM fact_monthly_sip fms
JOIN dim_date dd
    ON fms.date_key = dd.date_key
ORDER BY dd.year, dd.month;


-- 4. Transactions by state
SELECT
    state,
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_transactions DESC;


-- 5. Funds with expense ratio below 1%
SELECT
    scheme_name,
    fund_house,
    category,
    expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct ASC;


-- 6. Monthly AUM by fund house
SELECT
    dd.year,
    dd.month,
    dfh.fund_house,
    ROUND(fa.aum_crore, 2) AS aum_crore
FROM fact_aum fa
JOIN dim_date dd
    ON fa.date_key = dd.date_key
JOIN dim_fund_house dfh
    ON fa.fund_house_id = dfh.fund_house_id
ORDER BY dd.year, dd.month, fa.aum_crore DESC;


-- 7. Transaction analysis by transaction type
SELECT
    transaction_type,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount_inr), 2) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_amount_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY transaction_count DESC;


-- 8. Top 10 stocks by portfolio holding value
SELECT
    ds.stock_symbol,
    ds.stock_name,
    ds.sector,
    ROUND(SUM(fph.market_value_cr), 2) AS total_market_value_cr
FROM fact_portfolio_holdings fph
JOIN dim_stock ds
    ON fph.stock_symbol = ds.stock_symbol
GROUP BY ds.stock_symbol, ds.stock_name, ds.sector
ORDER BY total_market_value_cr DESC
LIMIT 10;


-- 9. Total net inflows by mutual fund category
SELECT
    dc.category,
    ROUND(SUM(fci.net_inflow_crore), 2) AS total_net_inflow_crore
FROM fact_category_inflows fci
JOIN dim_category dc
    ON fci.category_id = dc.category_id
GROUP BY dc.category
ORDER BY total_net_inflow_crore DESC;


-- 10. Top 10 funds by 3-year returns
SELECT
    df.scheme_name,
    df.fund_house,
    df.category,
    ROUND(fp.return_3yr_pct, 2) AS return_3yr_pct,
    ROUND(fp.sharpe_ratio, 2) AS sharpe_ratio
FROM fact_performance fp
JOIN dim_fund df
    ON fp.amfi_code = df.amfi_code
ORDER BY fp.return_3yr_pct DESC
LIMIT 10;
```