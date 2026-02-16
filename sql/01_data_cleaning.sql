-- ============================================
-- Script 1: Nettoyage des Données Bancaires
-- ============================================
-- Ce script nettoie les données transactionnelles brutes
-- pour préparer l'analyse et l'audit de conformité

-- Création de la table des transactions nettoyées
CREATE TABLE IF NOT EXISTS transactions_cleaned (
    transaction_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50),
    account_id VARCHAR(50),
    transaction_date DATE,
    transaction_type VARCHAR(20),
    amount DECIMAL(15, 2),
    currency VARCHAR(3),
    merchant_category VARCHAR(50),
    merchant_name VARCHAR(100),
    country_code VARCHAR(2),
    is_fraud BOOLEAN DEFAULT FALSE,
    cleaned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Suppression des doublons
DELETE FROM transactions_cleaned t1
WHERE EXISTS (
    SELECT 1 FROM transactions_cleaned t2
    WHERE t2.transaction_id = t1.transaction_id
    AND t2.cleaned_at > t1.cleaned_at
);

-- Nettoyage des valeurs nulles et invalides
INSERT INTO transactions_cleaned (
    transaction_id, customer_id, account_id, transaction_date,
    transaction_type, amount, currency, merchant_category,
    merchant_name, country_code, is_fraud
)
SELECT 
    transaction_id,
    COALESCE(customer_id, 'UNKNOWN') as customer_id,
    COALESCE(account_id, 'UNKNOWN') as account_id,
    CASE 
        WHEN transaction_date IS NULL THEN CURRENT_DATE
        WHEN transaction_date < '2000-01-01' THEN CURRENT_DATE
        ELSE transaction_date
    END as transaction_date,
    UPPER(TRIM(COALESCE(transaction_type, 'UNKNOWN'))) as transaction_type,
    CASE 
        WHEN amount IS NULL THEN 0
        WHEN amount < 0 THEN ABS(amount)
        ELSE amount
    END as amount,
    COALESCE(UPPER(currency), 'EUR') as currency,
    COALESCE(merchant_category, 'OTHER') as merchant_category,
    COALESCE(merchant_name, 'UNKNOWN') as merchant_name,
    COALESCE(UPPER(country_code), 'XX') as country_code,
    COALESCE(is_fraud, FALSE) as is_fraud
FROM transactions_raw
WHERE transaction_id IS NOT NULL
AND amount IS NOT NULL;

-- Normalisation des montants (conversion en EUR si nécessaire)
-- Note: Vous devrez adapter selon vos taux de change réels
UPDATE transactions_cleaned
SET amount = CASE currency
    WHEN 'USD' THEN amount * 0.85
    WHEN 'GBP' THEN amount * 1.15
    WHEN 'EUR' THEN amount
    ELSE amount * 0.85  -- Taux par défaut
END,
currency = 'EUR'
WHERE currency != 'EUR';

-- Détection des valeurs aberrantes (montants extrêmes)
CREATE TABLE IF NOT EXISTS outlier_transactions AS
SELECT *
FROM transactions_cleaned
WHERE amount > (
    SELECT AVG(amount) + 3 * STDDEV(amount)
    FROM transactions_cleaned
)
OR amount < (
    SELECT AVG(amount) - 3 * STDDEV(amount)
    FROM transactions_cleaned
);

-- Statistiques de nettoyage
SELECT 
    'Transactions nettoyées' as metric,
    COUNT(*) as count
FROM transactions_cleaned
UNION ALL
SELECT 
    'Transactions avec valeurs aberrantes',
    COUNT(*)
FROM outlier_transactions
UNION ALL
SELECT 
    'Montant total (EUR)',
    SUM(amount)
FROM transactions_cleaned;
