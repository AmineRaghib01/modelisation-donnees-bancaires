"""
Analyse Exploratoire des Données Bancaires
Analyse complète des données transactionnelles pour comprendre les patterns
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils import load_data, clean_transaction_data, convert_currency, generate_summary_statistics

# Configuration des graphiques
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10

def perform_eda(df, output_dir='data/processed'):
    """Effectue une analyse exploratoire complète"""
    print("=" * 60)
    print("ANALYSE EXPLORATOIRE DES DONNÉES BANCAIRES")
    print("=" * 60)
    
    # Nettoyage initial
    print("\n1. Nettoyage des données...")
    df_clean = clean_transaction_data(df)
    df_clean = convert_currency(df_clean)
    
    # Statistiques descriptives
    print("\n2. Statistiques descriptives...")
    summary = generate_summary_statistics(df_clean)
    print(f"   - Total d'enregistrements: {summary['total_records']:,}")
    print(f"   - Période: {summary['date_range']['start']} à {summary['date_range']['end']}")
    print(f"   - Montant total: {summary['total_amount']:,.2f} EUR")
    print(f"   - Montant moyen: {summary['avg_amount']:,.2f} EUR")
    print(f"   - Clients uniques: {summary['unique_customers']:,}")
    
    # Analyse des montants
    print("\n3. Analyse des montants transactionnels...")
    print(df_clean['amount'].describe())
    
    # Distribution des montants
    plt.figure(figsize=(15, 10))
    
    plt.subplot(2, 3, 1)
    plt.hist(df_clean['amount'], bins=50, edgecolor='black', alpha=0.7)
    plt.xlabel('Montant (EUR)')
    plt.ylabel('Fréquence')
    plt.title('Distribution des Montants')
    plt.yscale('log')
    
    plt.subplot(2, 3, 2)
    plt.boxplot(df_clean['amount'])
    plt.ylabel('Montant (EUR)')
    plt.title('Boxplot des Montants')
    
    # Analyse temporelle
    if 'transaction_date' in df_clean.columns:
        df_clean['year'] = df_clean['transaction_date'].dt.year
        df_clean['month'] = df_clean['transaction_date'].dt.month
        df_clean['day_of_week'] = df_clean['transaction_date'].dt.day_name()
        
        plt.subplot(2, 3, 3)
        monthly_transactions = df_clean.groupby(['year', 'month']).agg({
            'amount': 'sum',
            'transaction_id': 'count'
        }).reset_index()
        monthly_transactions['date'] = pd.to_datetime(
            monthly_transactions[['year', 'month']].assign(day=1)
        )
        plt.plot(monthly_transactions['date'], monthly_transactions['amount'])
        plt.xlabel('Date')
        plt.ylabel('Montant Total (EUR)')
        plt.title('Évolution Mensuelle des Transactions')
        plt.xticks(rotation=45)
        
        plt.subplot(2, 3, 4)
        day_counts = df_clean['day_of_week'].value_counts()
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        day_counts = day_counts.reindex([d for d in day_order if d in day_counts.index])
        plt.bar(range(len(day_counts)), day_counts.values)
        plt.xticks(range(len(day_counts)), day_counts.index, rotation=45)
        plt.ylabel('Nombre de Transactions')
        plt.title('Transactions par Jour de la Semaine')
    
    # Analyse par type de transaction
    if 'transaction_type' in df_clean.columns:
        plt.subplot(2, 3, 5)
        type_counts = df_clean['transaction_type'].value_counts().head(10)
        plt.barh(range(len(type_counts)), type_counts.values)
        plt.yticks(range(len(type_counts)), type_counts.index)
        plt.xlabel('Nombre de Transactions')
        plt.title('Top 10 Types de Transactions')
    
    # Analyse par catégorie de marchand
    if 'merchant_category' in df_clean.columns:
        plt.subplot(2, 3, 6)
        category_amounts = df_clean.groupby('merchant_category')['amount'].sum().sort_values(ascending=False).head(10)
        plt.barh(range(len(category_amounts)), category_amounts.values)
        plt.yticks(range(len(category_amounts)), category_amounts.index)
        plt.xlabel('Montant Total (EUR)')
        plt.title('Top 10 Catégories par Montant')
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/eda_analysis.png', dpi=300, bbox_inches='tight')
    print(f"\n   Graphiques sauvegardés dans {output_dir}/eda_analysis.png")
    
    # Analyse de corrélation
    print("\n4. Analyse de corrélation...")
    numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 1:
        correlation_matrix = df_clean[numeric_cols].corr()
        plt.figure(figsize=(10, 8))
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0, fmt='.2f')
        plt.title('Matrice de Corrélation')
        plt.tight_layout()
        plt.savefig(f'{output_dir}/correlation_matrix.png', dpi=300, bbox_inches='tight')
    
    # Analyse géographique
    if 'country_code' in df_clean.columns:
        print("\n5. Analyse géographique...")
        country_stats = df_clean.groupby('country_code').agg({
            'amount': ['sum', 'mean', 'count'],
            'customer_id': 'nunique'
        }).round(2)
        country_stats.columns = ['Total_Amount', 'Avg_Amount', 'Transaction_Count', 'Unique_Customers']
        country_stats = country_stats.sort_values('Total_Amount', ascending=False)
        print(country_stats.head(10))
        country_stats.to_csv(f'{output_dir}/country_statistics.csv')
    
    # Détection de valeurs aberrantes
    print("\n6. Détection de valeurs aberrantes...")
    Q1 = df_clean['amount'].quantile(0.25)
    Q3 = df_clean['amount'].quantile(0.75)
    IQR = Q3 - Q1
    outliers = df_clean[(df_clean['amount'] < Q1 - 1.5*IQR) | (df_clean['amount'] > Q3 + 1.5*IQR)]
    print(f"   - Valeurs aberrantes détectées: {len(outliers):,} ({len(outliers)/len(df_clean)*100:.2f}%)")
    
    # Sauvegarde des données nettoyées
    df_clean.to_csv(f'{output_dir}/cleaned_transactions.csv', index=False)
    print(f"\n7. Données nettoyées sauvegardées dans {output_dir}/cleaned_transactions.csv")
    
    # Rapport final
    print("\n" + "=" * 60)
    print("ANALYSE TERMINÉE")
    print("=" * 60)
    
    return df_clean


if __name__ == "__main__":
    # Chargement des données
    try:
        # Essayer de charger depuis le fichier d'exemple
        df = load_data('data/sample/sample_transactions.csv')
    except FileNotFoundError:
        print("Fichier de données non trouvé. Génération de données d'exemple...")
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from generate_sample_data import generate_sample_transactions
        df = generate_sample_transactions(10000)
        df.to_csv('data/sample/sample_transactions.csv', index=False)
    
    # Exécution de l'analyse
    df_clean = perform_eda(df)
