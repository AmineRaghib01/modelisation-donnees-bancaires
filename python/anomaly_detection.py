"""
Détection d'Anomalies Financières
Détection des transactions suspectes et anomalies dans les données bancaires
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import warnings
warnings.filterwarnings('ignore')

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils import load_data, clean_transaction_data, convert_currency

# Configuration
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def detect_anomalies(df, contamination=0.1, output_dir='data/processed'):
    """Détecte les anomalies dans les données transactionnelles"""
    print("=" * 60)
    print("DÉTECTION D'ANOMALIES FINANCIÈRES")
    print("=" * 60)
    
    # Nettoyage des données
    print("\n1. Préparation des données...")
    df_clean = clean_transaction_data(df)
    df_clean = convert_currency(df_clean)
    
    # Préparation des features pour la détection d'anomalies
    print("\n2. Préparation des features...")
    
    # Features au niveau transaction
    features = pd.DataFrame()
    features['amount'] = df_clean['amount']
    
    if 'transaction_date' in df_clean.columns:
        df_clean['hour'] = df_clean['transaction_date'].dt.hour
        df_clean['day_of_week'] = df_clean['transaction_date'].dt.dayofweek
        features['hour'] = df_clean['hour']
        features['day_of_week'] = df_clean['day_of_week']
    
    # Features au niveau client (agrégation)
    customer_stats = df_clean.groupby('customer_id').agg({
        'amount': ['mean', 'std', 'count'],
        'transaction_id': 'count'
    }).reset_index()
    customer_stats.columns = ['customer_id', 'avg_amount', 'std_amount', 'transaction_count', 'total_transactions']
    customer_stats = customer_stats.fillna(0)
    
    df_with_stats = df_clean.merge(customer_stats, on='customer_id', how='left')
    features['customer_avg_amount'] = df_with_stats['avg_amount']
    features['customer_std_amount'] = df_with_stats['std_amount']
    features['customer_transaction_count'] = df_with_stats['total_transactions']
    
    # Normalisation
    features = features.fillna(0)
    scaler = StandardScaler()
    features_scaled = scaler.fit_transform(features)
    
    # Détection d'anomalies avec Isolation Forest
    print(f"\n3. Détection d'anomalies (contamination={contamination})...")
    isolation_forest = IsolationForest(
        contamination=contamination,
        random_state=42,
        n_estimators=100
    )
    anomaly_labels = isolation_forest.fit_predict(features_scaled)
    
    df_clean['is_anomaly'] = (anomaly_labels == -1)
    df_clean['anomaly_score'] = isolation_forest.score_samples(features_scaled)
    
    n_anomalies = df_clean['is_anomaly'].sum()
    print(f"   - Anomalies détectées: {n_anomalies:,} ({n_anomalies/len(df_clean)*100:.2f}%)")
    
    # Analyse des anomalies
    print("\n4. Analyse des anomalies...")
    anomalies = df_clean[df_clean['is_anomaly'] == True]
    normal = df_clean[df_clean['is_anomaly'] == False]
    
    print("\n   Statistiques des transactions normales:")
    print(normal['amount'].describe())
    print("\n   Statistiques des transactions anormales:")
    print(anomalies['amount'].describe())
    
    # Visualisation
    plt.figure(figsize=(16, 12))
    
    # Distribution des montants
    plt.subplot(3, 3, 1)
    plt.hist(normal['amount'], bins=50, alpha=0.7, label='Normal', color='blue')
    plt.hist(anomalies['amount'], bins=50, alpha=0.7, label='Anomalie', color='red')
    plt.xlabel('Montant (EUR)')
    plt.ylabel('Fréquence')
    plt.title('Distribution des Montants: Normal vs Anomalie')
    plt.legend()
    plt.yscale('log')
    
    # Score d'anomalie
    plt.subplot(3, 3, 2)
    plt.hist(df_clean['anomaly_score'], bins=50, edgecolor='black', alpha=0.7)
    plt.axvline(x=df_clean[df_clean['is_anomaly']]['anomaly_score'].min(), 
                color='red', linestyle='--', label='Seuil')
    plt.xlabel('Score d\'Anomalie')
    plt.ylabel('Fréquence')
    plt.title('Distribution des Scores d\'Anomalie')
    plt.legend()
    
    # Analyse temporelle
    if 'transaction_date' in df_clean.columns:
        plt.subplot(3, 3, 3)
        daily_anomalies = df_clean.groupby(df_clean['transaction_date'].dt.date).agg({
            'is_anomaly': 'sum',
            'transaction_id': 'count'
        })
        daily_anomalies['anomaly_rate'] = daily_anomalies['is_anomaly'] / daily_anomalies['transaction_id'] * 100
        plt.plot(daily_anomalies.index, daily_anomalies['anomaly_rate'])
        plt.xlabel('Date')
        plt.ylabel('Taux d\'Anomalies (%)')
        plt.title('Évolution du Taux d\'Anomalies')
        plt.xticks(rotation=45)
    
    # Analyse par type de transaction
    if 'transaction_type' in df_clean.columns:
        plt.subplot(3, 3, 4)
        type_anomaly_rate = df_clean.groupby('transaction_type').agg({
            'is_anomaly': lambda x: x.sum() / len(x) * 100
        }).sort_values('is_anomaly', ascending=False).head(10)
        plt.barh(range(len(type_anomaly_rate)), type_anomaly_rate['is_anomaly'])
        plt.yticks(range(len(type_anomaly_rate)), type_anomaly_rate.index)
        plt.xlabel('Taux d\'Anomalies (%)')
        plt.title('Taux d\'Anomalies par Type')
    
    # Analyse par catégorie
    if 'merchant_category' in df_clean.columns:
        plt.subplot(3, 3, 5)
        category_anomaly_rate = df_clean.groupby('merchant_category').agg({
            'is_anomaly': lambda x: x.sum() / len(x) * 100
        }).sort_values('is_anomaly', ascending=False).head(10)
        plt.barh(range(len(category_anomaly_rate)), category_anomaly_rate['is_anomaly'])
        plt.yticks(range(len(category_anomaly_rate)), category_anomaly_rate.index)
        plt.xlabel('Taux d\'Anomalies (%)')
        plt.title('Taux d\'Anomalies par Catégorie')
    
    # Analyse géographique
    if 'country_code' in df_clean.columns:
        plt.subplot(3, 3, 6)
        country_anomaly_rate = df_clean.groupby('country_code').agg({
            'is_anomaly': lambda x: x.sum() / len(x) * 100
        }).sort_values('is_anomaly', ascending=False).head(10)
        plt.barh(range(len(country_anomaly_rate)), country_anomaly_rate['is_anomaly'])
        plt.yticks(range(len(country_anomaly_rate)), country_anomaly_rate.index)
        plt.xlabel('Taux d\'Anomalies (%)')
        plt.title('Taux d\'Anomalies par Pays')
    
    # Top clients avec anomalies
    plt.subplot(3, 3, 7)
    customer_anomalies = anomalies.groupby('customer_id').size().sort_values(ascending=False).head(10)
    plt.barh(range(len(customer_anomalies)), customer_anomalies.values)
    plt.yticks(range(len(customer_anomalies)), customer_anomalies.index)
    plt.xlabel('Nombre d\'Anomalies')
    plt.title('Top 10 Clients avec Anomalies')
    
    # Scatter plot montant vs score
    plt.subplot(3, 3, 8)
    plt.scatter(normal['amount'], normal['anomaly_score'], alpha=0.3, label='Normal', s=10)
    plt.scatter(anomalies['amount'], anomalies['anomaly_score'], alpha=0.5, label='Anomalie', s=20, color='red')
    plt.xlabel('Montant (EUR)')
    plt.ylabel('Score d\'Anomalie')
    plt.title('Montant vs Score d\'Anomalie')
    plt.legend()
    plt.xscale('log')
    
    # Analyse horaire
    if 'hour' in df_clean.columns:
        plt.subplot(3, 3, 9)
        hourly_anomaly_rate = df_clean.groupby('hour').agg({
            'is_anomaly': lambda x: x.sum() / len(x) * 100
        })
        plt.bar(hourly_anomaly_rate.index, hourly_anomaly_rate['is_anomaly'])
        plt.xlabel('Heure')
        plt.ylabel('Taux d\'Anomalies (%)')
        plt.title('Taux d\'Anomalies par Heure')
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/anomaly_detection.png', dpi=300, bbox_inches='tight')
    print(f"\n   Graphiques sauvegardés dans {output_dir}/anomaly_detection.png")
    
    # Règles de détection supplémentaires
    print("\n5. Application de règles de détection supplémentaires...")
    
    # Transactions à montant très élevé
    high_amount_threshold = df_clean['amount'].quantile(0.99)
    df_clean['high_amount_flag'] = df_clean['amount'] > high_amount_threshold
    
    # Transactions multiples le même jour
    daily_transactions = df_clean.groupby(['customer_id', df_clean['transaction_date'].dt.date]).size()
    daily_transactions = daily_transactions[daily_transactions > 10].reset_index(name='daily_count')
    df_clean['multiple_daily_flag'] = df_clean.apply(
        lambda x: (x['customer_id'], x['transaction_date'].date()) in 
        zip(daily_transactions['customer_id'], daily_transactions['transaction_date']), axis=1
    )
    
    # Transactions dans des pays étrangers
    if 'country_code' in df_clean.columns:
        customer_countries = df_clean.groupby('customer_id')['country_code'].apply(set)
        df_clean['foreign_transaction_flag'] = df_clean.apply(
            lambda x: x['country_code'] not in customer_countries.get(x['customer_id'], set()), axis=1
        )
    
    # Score de risque combiné
    risk_score = 0
    risk_score += df_clean['is_anomaly'].astype(int) * 3
    risk_score += df_clean['high_amount_flag'].astype(int) * 2
    risk_score += df_clean['multiple_daily_flag'].astype(int) * 2
    if 'foreign_transaction_flag' in df_clean.columns:
        risk_score += df_clean['foreign_transaction_flag'].astype(int) * 1
    
    df_clean['risk_score'] = risk_score
    df_clean['high_risk'] = df_clean['risk_score'] >= 3
    
    high_risk_count = df_clean['high_risk'].sum()
    print(f"   - Transactions à haut risque: {high_risk_count:,} ({high_risk_count/len(df_clean)*100:.2f}%)")
    
    # Sauvegarde des résultats
    anomalies_final = df_clean[df_clean['high_risk'] == True][
        ['transaction_id', 'customer_id', 'transaction_date', 'amount', 'transaction_type',
         'merchant_category', 'country_code', 'is_anomaly', 'anomaly_score', 'risk_score']
    ].copy()
    
    anomalies_final.to_csv(f'{output_dir}/detected_anomalies.csv', index=False)
    df_clean.to_csv(f'{output_dir}/transactions_with_anomaly_flags.csv', index=False)
    
    print(f"\n6. Résultats sauvegardés:")
    print(f"   - {output_dir}/detected_anomalies.csv")
    print(f"   - {output_dir}/transactions_with_anomaly_flags.csv")
    
    print("\n" + "=" * 60)
    print("DÉTECTION D'ANOMALIES TERMINÉE")
    print("=" * 60)
    
    return df_clean, anomalies_final


if __name__ == "__main__":
    # Chargement des données
    try:
        df = load_data('data/sample/sample_transactions.csv')
    except FileNotFoundError:
        print("Fichier de données non trouvé. Génération de données d'exemple...")
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from generate_sample_data import generate_sample_transactions
        df = generate_sample_transactions(10000)
        df.to_csv('data/sample/sample_transactions.csv', index=False)
    
    # Exécution de la détection d'anomalies
    df_with_anomalies, anomalies = detect_anomalies(df)
