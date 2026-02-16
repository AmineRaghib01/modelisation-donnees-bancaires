"""
Utilitaires pour l'analyse de données bancaires
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')


def load_data(file_path):
    """Charge les données depuis un fichier CSV ou Excel"""
    if file_path.endswith('.csv'):
        return pd.read_csv(file_path)
    elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
        return pd.read_excel(file_path)
    else:
        raise ValueError("Format de fichier non supporté. Utilisez CSV ou Excel.")


def clean_transaction_data(df):
    """Nettoie les données transactionnelles"""
    df = df.copy()
    
    # Suppression des doublons
    df = df.drop_duplicates(subset=['transaction_id'], keep='last')
    
    # Nettoyage des dates
    if 'transaction_date' in df.columns:
        df['transaction_date'] = pd.to_datetime(df['transaction_date'], errors='coerce')
    
    # Nettoyage des montants
    if 'amount' in df.columns:
        df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        df['amount'] = df['amount'].abs()  # Valeurs absolues
        df['amount'] = df['amount'].fillna(0)
    
    # Normalisation des types de transaction
    if 'transaction_type' in df.columns:
        df['transaction_type'] = df['transaction_type'].str.upper().str.strip()
        df['transaction_type'] = df['transaction_type'].fillna('UNKNOWN')
    
    # Normalisation des devises
    if 'currency' in df.columns:
        df['currency'] = df['currency'].str.upper().str.strip()
        df['currency'] = df['currency'].fillna('EUR')
    
    return df


def convert_currency(df, target_currency='EUR'):
    """Convertit les montants en une devise cible"""
    exchange_rates = {
        'USD': 0.85,
        'GBP': 1.15,
        'EUR': 1.0,
        'CHF': 0.92
    }
    
    if 'currency' in df.columns and 'amount' in df.columns:
        for currency, rate in exchange_rates.items():
            mask = df['currency'] == currency
            df.loc[mask, 'amount'] = df.loc[mask, 'amount'] * rate
            df.loc[mask, 'currency'] = target_currency
    
    return df


def calculate_rfm_scores(df, customer_col='customer_id', date_col='transaction_date', 
                        amount_col='amount'):
    """Calcule les scores RFM (Recency, Frequency, Monetary)"""
    if date_col not in df.columns or amount_col not in df.columns:
        raise ValueError("Les colonnes date et amount sont requises")
    
    # Date de référence (dernière date dans les données)
    reference_date = df[date_col].max()
    
    # Calcul RFM
    rfm = df.groupby(customer_col).agg({
        date_col: lambda x: (reference_date - x.max()).days,  # Recency
        customer_col: 'count',  # Frequency
        amount_col: 'sum'  # Monetary
    }).rename(columns={
        date_col: 'Recency',
        customer_col: 'Frequency',
        amount_col: 'Monetary'
    })
    
    # Scores RFM (1-5, où 5 est le meilleur)
    rfm['R_Score'] = pd.qcut(rfm['Recency'].rank(method='first'), 5, labels=[5,4,3,2,1])
    rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1,2,3,4,5])
    rfm['M_Score'] = pd.qcut(rfm['Monetary'].rank(method='first'), 5, labels=[1,2,3,4,5])
    
    # Score RFM combiné
    rfm['RFM_Score'] = rfm['R_Score'].astype(int) + rfm['F_Score'].astype(int) + rfm['M_Score'].astype(int)
    
    return rfm


def detect_outliers_iqr(df, column, multiplier=1.5):
    """Détecte les valeurs aberrantes en utilisant la méthode IQR"""
    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - multiplier * IQR
    upper_bound = Q3 + multiplier * IQR
    
    outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
    return outliers


def generate_summary_statistics(df):
    """Génère des statistiques descriptives"""
    summary = {
        'total_records': len(df),
        'date_range': {
            'start': df['transaction_date'].min() if 'transaction_date' in df.columns else None,
            'end': df['transaction_date'].max() if 'transaction_date' in df.columns else None
        },
        'total_amount': df['amount'].sum() if 'amount' in df.columns else None,
        'avg_amount': df['amount'].mean() if 'amount' in df.columns else None,
        'unique_customers': df['customer_id'].nunique() if 'customer_id' in df.columns else None,
        'unique_transactions': df['transaction_id'].nunique() if 'transaction_id' in df.columns else None
    }
    return summary


def save_results(df, filepath, format='csv'):
    """Sauvegarde les résultats dans un fichier"""
    if format == 'csv':
        df.to_csv(filepath, index=False)
    elif format == 'excel':
        df.to_excel(filepath, index=False)
    else:
        raise ValueError("Format non supporté. Utilisez 'csv' ou 'excel'")
