"""
Segmentation de la Clientèle Bancaire
Segmentation des clients en utilisant RFM et K-means clustering
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import warnings
warnings.filterwarnings('ignore')

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils import load_data, clean_transaction_data, convert_currency, calculate_rfm_scores

# Configuration
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def perform_customer_segmentation(df, n_clusters=5, output_dir='data/processed'):
    """Effectue la segmentation de la clientèle"""
    print("=" * 60)
    print("SEGMENTATION DE LA CLIENTÈLE")
    print("=" * 60)
    
    # Nettoyage des données
    print("\n1. Préparation des données...")
    df_clean = clean_transaction_data(df)
    df_clean = convert_currency(df_clean)
    
    # Calcul des scores RFM
    print("\n2. Calcul des scores RFM...")
    rfm = calculate_rfm_scores(df_clean)
    print(f"   - Clients analysés: {len(rfm):,}")
    print("\n   Statistiques RFM:")
    print(rfm[['Recency', 'Frequency', 'Monetary']].describe())
    
    # Préparation pour le clustering
    print("\n3. Préparation pour le clustering...")
    rfm_features = rfm[['Recency', 'Frequency', 'Monetary']].copy()
    
    # Normalisation (log transform pour gérer la skewness)
    rfm_features['Recency'] = np.log1p(rfm_features['Recency'])
    rfm_features['Frequency'] = np.log1p(rfm_features['Frequency'])
    rfm_features['Monetary'] = np.log1p(rfm_features['Monetary'])
    
    # Standardisation
    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(rfm_features)
    rfm_scaled_df = pd.DataFrame(rfm_scaled, columns=['Recency', 'Frequency', 'Monetary'], index=rfm.index)
    
    # Détermination du nombre optimal de clusters (méthode du coude)
    print("\n4. Détermination du nombre optimal de clusters...")
    inertias = []
    K_range = range(2, 11)
    for k in K_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        kmeans.fit(rfm_scaled_df)
        inertias.append(kmeans.inertia_)
    
    plt.figure(figsize=(15, 10))
    plt.subplot(2, 2, 1)
    plt.plot(K_range, inertias, 'bo-')
    plt.xlabel('Nombre de Clusters')
    plt.ylabel('Inertie')
    plt.title('Méthode du Coude pour K-means')
    plt.grid(True)
    
    # Clustering K-means
    print(f"\n5. Clustering avec {n_clusters} segments...")
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    rfm['Cluster'] = kmeans.fit_predict(rfm_scaled_df)
    
    # Analyse des clusters
    print("\n6. Analyse des segments...")
    cluster_summary = rfm.groupby('Cluster').agg({
        'Recency': 'mean',
        'Frequency': 'mean',
        'Monetary': 'mean',
        'RFM_Score': 'mean'
    }).round(2)
    cluster_summary['Count'] = rfm.groupby('Cluster').size()
    cluster_summary['Percentage'] = (cluster_summary['Count'] / len(rfm) * 100).round(2)
    
    print("\n   Résumé des segments:")
    print(cluster_summary)
    
    # Visualisation des clusters
    # PCA pour visualisation 2D
    pca = PCA(n_components=2)
    rfm_pca = pca.fit_transform(rfm_scaled_df)
    rfm_pca_df = pd.DataFrame(rfm_pca, columns=['PC1', 'PC2'], index=rfm.index)
    rfm_pca_df['Cluster'] = rfm['Cluster']
    
    plt.subplot(2, 2, 2)
    scatter = plt.scatter(rfm_pca_df['PC1'], rfm_pca_df['PC2'], 
                         c=rfm_pca_df['Cluster'], cmap='viridis', alpha=0.6)
    plt.xlabel(f'PC1 ({pca.explained_variance_ratio_[0]:.2%} variance)')
    plt.ylabel(f'PC2 ({pca.explained_variance_ratio_[1]:.2%} variance)')
    plt.title('Segmentation des Clients (PCA)')
    plt.colorbar(scatter)
    
    # Distribution des clusters
    plt.subplot(2, 2, 3)
    cluster_counts = rfm['Cluster'].value_counts().sort_index()
    plt.bar(cluster_counts.index, cluster_counts.values)
    plt.xlabel('Cluster')
    plt.ylabel('Nombre de Clients')
    plt.title('Distribution des Clusters')
    
    # Caractéristiques moyennes par cluster
    plt.subplot(2, 2, 4)
    cluster_means = rfm.groupby('Cluster')[['Recency', 'Frequency', 'Monetary']].mean()
    x = np.arange(len(cluster_means.columns))
    width = 0.15
    for i, cluster in enumerate(cluster_means.index):
        plt.bar(x + i*width, cluster_means.loc[cluster], width, label=f'Cluster {cluster}')
    plt.xlabel('Métrique RFM')
    plt.ylabel('Valeur Moyenne (normalisée)')
    plt.title('Caractéristiques Moyennes par Cluster')
    plt.xticks(x + width * (len(cluster_means) - 1) / 2, cluster_means.columns)
    plt.legend()
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/customer_segmentation.png', dpi=300, bbox_inches='tight')
    print(f"\n   Graphiques sauvegardés dans {output_dir}/customer_segmentation.png")
    
    # Définition des segments (basé sur RFM)
    def assign_segment(row):
        r_score = row['R_Score']
        f_score = row['F_Score']
        m_score = row['M_Score']
        
        if r_score >= 4 and f_score >= 4 and m_score >= 4:
            return 'Champions'
        elif r_score >= 3 and f_score >= 3 and m_score >= 3:
            return 'Clients Fidèles'
        elif r_score >= 4 and f_score <= 2:
            return 'Nouveaux Clients'
        elif r_score <= 2 and f_score >= 3:
            return 'À Risque'
        elif r_score <= 2 and f_score <= 2:
            return 'Perdus'
        else:
            return 'Potentiels'
    
    rfm['Segment_RFM'] = rfm.apply(assign_segment, axis=1)
    
    # Analyse des segments RFM
    print("\n7. Analyse des segments RFM...")
    segment_summary = rfm.groupby('Segment_RFM').agg({
        'Recency': 'mean',
        'Frequency': 'mean',
        'Monetary': 'mean'
    }).round(2)
    segment_summary['Count'] = rfm.groupby('Segment_RFM').size()
    segment_summary['Percentage'] = (segment_summary['Count'] / len(rfm) * 100).round(2)
    print(segment_summary)
    
    # Sauvegarde des résultats
    rfm_final = rfm[['Recency', 'Frequency', 'Monetary', 'R_Score', 'F_Score', 'M_Score', 
                     'RFM_Score', 'Cluster', 'Segment_RFM']].copy()
    rfm_final.to_csv(f'{output_dir}/customer_segments.csv')
    print(f"\n8. Résultats sauvegardés dans {output_dir}/customer_segments.csv")
    
    print("\n" + "=" * 60)
    print("SEGMENTATION TERMINÉE")
    print("=" * 60)
    
    return rfm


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
    
    # Exécution de la segmentation
    segments = perform_customer_segmentation(df)
