-- ============================================
-- Script 3: Audit de Conformité
-- ============================================
-- Requêtes spécifiques pour l'audit de conformité bancaire

-- 1. Transactions nécessitant une vérification (montants élevés)
SELECT 
    transaction_id,
    customer_id,
    transaction_date,
    amount,
    transaction_type,
    merchant_name,
    country_code,
    'HIGH_VALUE' as audit_reason
FROM transactions_cleaned
WHERE amount > 10000
ORDER BY amount DESC;

-- 2. Clients avec activité transactionnelle suspecte
SELECT 
    c.customer_id,
    c.customer_segment,
    c.risk_level,
    COUNT(t.transaction_id) as transaction_count,
    SUM(t.amount) as total_amount,
    COUNT(DISTINCT t.country_code) as countries_count,
    COUNT(CASE WHEN t.amount > 10000 THEN 1 END) as high_value_count,
    MAX(t.transaction_date) as last_transaction
FROM customers c
JOIN transactions_cleaned t ON c.customer_id = t.customer_id
GROUP BY c.customer_id, c.customer_segment, c.risk_level
HAVING 
    SUM(t.amount) > 50000
    OR COUNT(DISTINCT t.country_code) > 5
    OR COUNT(CASE WHEN t.amount > 10000 THEN 1 END) > 3
ORDER BY total_amount DESC;

-- 3. Analyse des transactions par catégorie de marchand
SELECT 
    merchant_category,
    COUNT(*) as transaction_count,
    SUM(amount) as total_amount,
    AVG(amount) as avg_amount,
    COUNT(DISTINCT customer_id) as unique_customers,
    COUNT(CASE WHEN is_fraud = TRUE THEN 1 END) as fraud_count,
    ROUND(COUNT(CASE WHEN is_fraud = TRUE THEN 1 END) * 100.0 / COUNT(*), 2) as fraud_rate
FROM transactions_cleaned
GROUP BY merchant_category
ORDER BY total_amount DESC;

-- 4. Transactions multiples dans une courte période (possible blanchiment)
SELECT 
    customer_id,
    transaction_date,
    COUNT(*) as transactions_count,
    SUM(amount) as total_amount,
    GROUP_CONCAT(transaction_id) as transaction_ids
FROM transactions_cleaned
GROUP BY customer_id, transaction_date
HAVING COUNT(*) > 10
ORDER BY transactions_count DESC;

-- 5. Analyse géographique des transactions
SELECT 
    country_code,
    COUNT(*) as transaction_count,
    SUM(amount) as total_amount,
    COUNT(DISTINCT customer_id) as unique_customers,
    COUNT(CASE WHEN is_fraud = TRUE THEN 1 END) as fraud_count
FROM transactions_cleaned
GROUP BY country_code
ORDER BY total_amount DESC;

-- 6. Transactions en dehors des heures normales (potentiellement suspectes)
SELECT 
    transaction_id,
    customer_id,
    transaction_date,
    EXTRACT(HOUR FROM transaction_date) as transaction_hour,
    amount,
    merchant_category
FROM transactions_cleaned
WHERE EXTRACT(HOUR FROM transaction_date) < 6 
   OR EXTRACT(HOUR FROM transaction_date) > 22
ORDER BY transaction_date DESC;

-- 7. Clients avec croissance rapide des transactions
WITH monthly_transactions AS (
    SELECT 
        customer_id,
        DATE_TRUNC('month', transaction_date) as month,
        COUNT(*) as transaction_count,
        SUM(amount) as total_amount
    FROM transactions_cleaned
    GROUP BY customer_id, DATE_TRUNC('month', transaction_date)
),
growth_analysis AS (
    SELECT 
        customer_id,
        month,
        transaction_count,
        total_amount,
        LAG(total_amount) OVER (PARTITION BY customer_id ORDER BY month) as prev_month_amount,
        LAG(transaction_count) OVER (PARTITION BY customer_id ORDER BY month) as prev_month_count
    FROM monthly_transactions
)
SELECT 
    customer_id,
    month,
    transaction_count,
    total_amount,
    ROUND((total_amount - prev_month_amount) / NULLIF(prev_month_amount, 0) * 100, 2) as amount_growth_pct,
    ROUND((transaction_count - prev_month_count) / NULLIF(prev_month_count, 0) * 100, 2) as count_growth_pct
FROM growth_analysis
WHERE prev_month_amount IS NOT NULL
  AND ((total_amount - prev_month_amount) / NULLIF(prev_month_amount, 0) * 100) > 200
ORDER BY amount_growth_pct DESC;

-- 8. Rapport de conformité global
SELECT 
    'Total Transactions Audited' as metric,
    COUNT(*) as value
FROM transactions_cleaned
UNION ALL
SELECT 
    'High Value Transactions (>10K)',
    COUNT(*)
FROM transactions_cleaned
WHERE amount > 10000
UNION ALL
SELECT 
    'Fraudulent Transactions',
    COUNT(*)
FROM transactions_cleaned
WHERE is_fraud = TRUE
UNION ALL
SELECT 
    'Customers Requiring Review',
    COUNT(DISTINCT customer_id)
FROM transactions_cleaned
WHERE amount > 10000
UNION ALL
SELECT 
    'Total Amount Audited (EUR)',
    SUM(amount)
FROM transactions_cleaned;
