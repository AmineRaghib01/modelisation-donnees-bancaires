-- ============================================
-- Script 2: Modélisation des Données Bancaires
-- ============================================
-- Création du schéma de données pour l'audit de conformité

-- Table des clients
CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(255),
    phone VARCHAR(20),
    date_of_birth DATE,
    registration_date DATE,
    customer_segment VARCHAR(50),
    risk_level VARCHAR(20),
    country VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table des comptes
CREATE TABLE IF NOT EXISTS accounts (
    account_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50),
    account_type VARCHAR(50),
    balance DECIMAL(15, 2),
    currency VARCHAR(3),
    open_date DATE,
    status VARCHAR(20),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Table des transactions (déjà créée dans le script de nettoyage)
-- Ajout d'index pour améliorer les performances
CREATE INDEX IF NOT EXISTS idx_trans_customer ON transactions_cleaned(customer_id);
CREATE INDEX IF NOT EXISTS idx_trans_date ON transactions_cleaned(transaction_date);
CREATE INDEX IF NOT EXISTS idx_trans_type ON transactions_cleaned(transaction_type);
CREATE INDEX IF NOT EXISTS idx_trans_amount ON transactions_cleaned(amount);

-- Vue pour l'analyse des transactions par client
CREATE OR REPLACE VIEW customer_transaction_summary AS
SELECT 
    c.customer_id,
    c.customer_segment,
    c.risk_level,
    COUNT(t.transaction_id) as total_transactions,
    SUM(t.amount) as total_amount,
    AVG(t.amount) as avg_transaction_amount,
    MIN(t.amount) as min_transaction_amount,
    MAX(t.amount) as max_transaction_amount,
    COUNT(DISTINCT DATE(t.transaction_date)) as active_days,
    COUNT(CASE WHEN t.is_fraud = TRUE THEN 1 END) as fraud_count,
    COUNT(DISTINCT t.merchant_category) as unique_categories,
    COUNT(DISTINCT t.country_code) as unique_countries
FROM customers c
LEFT JOIN transactions_cleaned t ON c.customer_id = t.customer_id
GROUP BY c.customer_id, c.customer_segment, c.risk_level;

-- Vue pour l'analyse temporelle
CREATE OR REPLACE VIEW daily_transaction_summary AS
SELECT 
    transaction_date,
    COUNT(*) as transaction_count,
    SUM(amount) as total_amount,
    AVG(amount) as avg_amount,
    COUNT(DISTINCT customer_id) as unique_customers,
    COUNT(CASE WHEN is_fraud = TRUE THEN 1 END) as fraud_count,
    COUNT(DISTINCT merchant_category) as unique_categories
FROM transactions_cleaned
GROUP BY transaction_date
ORDER BY transaction_date DESC;

-- Vue pour l'audit de conformité
CREATE OR REPLACE VIEW compliance_audit_view AS
SELECT 
    c.customer_id,
    c.customer_segment,
    c.risk_level,
    COUNT(t.transaction_id) as transaction_count,
    SUM(t.amount) as total_amount,
    MAX(t.amount) as max_single_transaction,
    COUNT(CASE WHEN t.amount > 10000 THEN 1 END) as high_value_transactions,
    COUNT(DISTINCT t.country_code) as transaction_countries,
    COUNT(CASE WHEN t.is_fraud = TRUE THEN 1 END) as fraud_flags,
    MAX(t.transaction_date) as last_transaction_date,
    CASE 
        WHEN SUM(t.amount) > 100000 THEN 'HIGH_RISK'
        WHEN SUM(t.amount) > 50000 THEN 'MEDIUM_RISK'
        ELSE 'LOW_RISK'
    END as compliance_risk_level
FROM customers c
LEFT JOIN transactions_cleaned t ON c.customer_id = t.customer_id
GROUP BY c.customer_id, c.customer_segment, c.risk_level
HAVING COUNT(t.transaction_id) > 0;

-- Requête pour identifier les transactions suspectes
CREATE OR REPLACE VIEW suspicious_transactions AS
SELECT 
    t.*,
    c.risk_level as customer_risk_level,
    CASE 
        WHEN t.amount > (SELECT AVG(amount) + 2 * STDDEV(amount) FROM transactions_cleaned) THEN TRUE
        ELSE FALSE
    END as is_amount_outlier,
    CASE 
        WHEN t.country_code != c.country THEN TRUE
        ELSE FALSE
    END as is_foreign_transaction
FROM transactions_cleaned t
JOIN customers c ON t.customer_id = c.customer_id
WHERE t.is_fraud = TRUE
   OR t.amount > 10000
   OR (t.country_code != c.country AND t.amount > 5000);

-- Statistiques du modèle
SELECT 
    'Total Customers' as metric,
    COUNT(*) as value
FROM customers
UNION ALL
SELECT 
    'Total Accounts',
    COUNT(*)
FROM accounts
UNION ALL
SELECT 
    'Total Transactions',
    COUNT(*)
FROM transactions_cleaned
UNION ALL
SELECT 
    'High Risk Customers',
    COUNT(*)
FROM customers
WHERE risk_level = 'HIGH';
