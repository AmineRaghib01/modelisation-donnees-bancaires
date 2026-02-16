"""
Génération de Données d'Exemple
Génère des données transactionnelles bancaires réalistes pour les tests
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_sample_transactions(n_transactions=10000, start_date='2023-01-01', end_date='2024-12-31'):
    """Génère des données transactionnelles d'exemple"""
    
    # Paramètres
    n_customers = int(n_transactions / 50)  # Environ 50 transactions par client
    n_accounts = n_customers * 1.2  # Plus de comptes que de clients
    
    # Dates
    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d')
    date_range = (end - start).days
    
    # Catégories et types
    transaction_types = ['DEBIT', 'CREDIT', 'TRANSFER', 'PAYMENT', 'WITHDRAWAL', 'DEPOSIT']
    merchant_categories = ['GROCERY', 'RESTAURANT', 'GAS_STATION', 'ONLINE_SHOPPING', 
                          'UTILITIES', 'ENTERTAINMENT', 'TRAVEL', 'HEALTHCARE', 'EDUCATION', 'OTHER']
    countries = ['FR', 'US', 'GB', 'DE', 'IT', 'ES', 'CH', 'BE', 'NL', 'PT']
    currencies = ['EUR', 'USD', 'GBP']
    
    # Génération des données
    transactions = []
    
    for i in range(n_transactions):
        # Date aléatoire
        days_offset = random.randint(0, date_range)
        transaction_date = start + timedelta(days=days_offset)
        
        # Heure aléatoire (avec plus de transactions pendant la journée)
        # Probabilités normalisées pour 24 heures
        hour_probs = [0.01]*6 + [0.05]*6 + [0.08]*6 + [0.02]*6
        hour_probs = [p/sum(hour_probs) for p in hour_probs]  # Normaliser
        hour = np.random.choice(range(24), p=hour_probs)
        transaction_date = transaction_date.replace(hour=hour, minute=random.randint(0, 59))
        
        # Client et compte
        customer_id = f"CUST_{random.randint(1, n_customers):05d}"
        account_id = f"ACC_{random.randint(1, int(n_accounts)):05d}"
        
        # Type et montant
        transaction_type = random.choice(transaction_types)
        
        # Distribution des montants (log-normal pour réalisme)
        base_amount = np.random.lognormal(mean=3, sigma=1.5)
        
        # Ajustement selon le type
        if transaction_type in ['PAYMENT', 'DEBIT']:
            amount = base_amount * random.uniform(10, 500)
        elif transaction_type in ['TRANSFER', 'WITHDRAWAL']:
            amount = base_amount * random.uniform(50, 2000)
        else:
            amount = base_amount * random.uniform(100, 10000)
        
        amount = round(amount, 2)
        
        # Catégorie et marchand
        merchant_category = random.choice(merchant_categories)
        merchant_names = {
            'GROCERY': ['Supermarket A', 'Grocery Store B', 'Market C'],
            'RESTAURANT': ['Restaurant X', 'Cafe Y', 'Fast Food Z'],
            'GAS_STATION': ['Gas Station 1', 'Fuel Stop 2'],
            'ONLINE_SHOPPING': ['Amazon', 'eBay', 'Online Store'],
            'UTILITIES': ['Electric Co', 'Water Co', 'Internet Provider'],
            'ENTERTAINMENT': ['Cinema', 'Theater', 'Concert Hall'],
            'TRAVEL': ['Airline', 'Hotel', 'Travel Agency'],
            'HEALTHCARE': ['Pharmacy', 'Hospital', 'Clinic'],
            'EDUCATION': ['University', 'School', 'Library'],
            'OTHER': ['Store', 'Shop', 'Service']
        }
        merchant_name = random.choice(merchant_names.get(merchant_category, ['Unknown']))
        
        # Pays et devise
        country_code = random.choice(countries)
        currency = random.choice(currencies)
        
        # Fraude (petit pourcentage)
        is_fraud = random.random() < 0.02  # 2% de fraude
        
        # Si fraude, augmenter les montants ou rendre suspect
        if is_fraud:
            amount = amount * random.uniform(2, 10)
            # Parfois transaction dans pays étranger
            if random.random() < 0.3:
                country_code = random.choice([c for c in countries if c != 'FR'])
        
        transaction_id = f"TXN_{i+1:08d}"
        
        transactions.append({
            'transaction_id': transaction_id,
            'customer_id': customer_id,
            'account_id': account_id,
            'transaction_date': transaction_date,
            'transaction_type': transaction_type,
            'amount': amount,
            'currency': currency,
            'merchant_category': merchant_category,
            'merchant_name': merchant_name,
            'country_code': country_code,
            'is_fraud': is_fraud
        })
    
    df = pd.DataFrame(transactions)
    
    # Trier par date
    df = df.sort_values('transaction_date').reset_index(drop=True)
    
    return df


if __name__ == "__main__":
    print("Génération de données d'exemple...")
    df = generate_sample_transactions(10000)
    
    # Créer le dossier si nécessaire
    import os
    os.makedirs('data/sample', exist_ok=True)
    
    # Sauvegarder
    df.to_csv('data/sample/sample_transactions.csv', index=False)
    print(f"Données générées: {len(df):,} transactions")
    print(f"Sauvegardées dans: data/sample/sample_transactions.csv")
    print(f"\nAperçu des données:")
    print(df.head())
    print(f"\nStatistiques:")
    print(df.describe())
