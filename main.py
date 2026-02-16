"""
Script Principal - Modélisation de Données Bancaires
Exécute toutes les analyses du projet
"""
import os
import sys

# Ajouter le dossier python au path
sys.path.append('python')

from python.generate_sample_data import generate_sample_transactions
from python.create_excel_template import create_compliance_template
from python.exploratory_analysis import perform_eda
from python.customer_segmentation import perform_customer_segmentation
from python.anomaly_detection import detect_anomalies

def main():
    """Fonction principale"""
    print("=" * 70)
    print("PROJET: MODÉLISATION DE DONNÉES BANCAIRES")
    print("=" * 70)
    
    # Créer les dossiers nécessaires
    print("\n1. Création des dossiers...")
    directories = [
        'data/raw',
        'data/processed',
        'data/sample',
        'excel',
        'output'
    ]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"   [OK] {directory}")
    
    # Générer les données d'exemple si nécessaire
    print("\n2. Préparation des données...")
    sample_file = 'data/sample/sample_transactions.csv'
    if not os.path.exists(sample_file):
        print("   Génération de données d'exemple...")
        df = generate_sample_transactions(10000)
        df.to_csv(sample_file, index=False)
        print(f"   [OK] {len(df):,} transactions generees")
    else:
        print(f"   [OK] Donnees existantes trouvees: {sample_file}")
        import pandas as pd
        df = pd.read_csv(sample_file)
        print(f"   [OK] {len(df):,} transactions chargees")
    
    # Créer le template Excel
    print("\n3. Creation du template Excel...")
    excel_file = 'excel/compliance_template.xlsx'
    if not os.path.exists(excel_file):
        create_compliance_template(excel_file)
        print(f"   [OK] Template cree: {excel_file}")
    else:
        print(f"   [OK] Template existant: {excel_file}")
    
    # Exécuter les analyses
    print("\n4. Execution des analyses...")
    
    print("\n   4.1 Analyse Exploratoire...")
    try:
        df_clean = perform_eda(df, output_dir='data/processed')
        print("   [OK] Analyse exploratoire terminee")
    except Exception as e:
        print(f"   [ERREUR] {e}")
    
    print("\n   4.2 Segmentation de la Clientele...")
    try:
        segments = perform_customer_segmentation(df, output_dir='data/processed')
        print("   [OK] Segmentation terminee")
    except Exception as e:
        print(f"   [ERREUR] {e}")
    
    print("\n   4.3 Detection d'Anomalies...")
    try:
        df_with_anomalies, anomalies = detect_anomalies(df, output_dir='data/processed')
        print(f"   [OK] {len(anomalies):,} anomalies detectees")
    except Exception as e:
        print(f"   ✗ Erreur: {e}")
    
    print("\n" + "=" * 70)
    print("PROJET TERMINÉ AVEC SUCCÈS!")
    print("=" * 70)
    print("\nFichiers générés:")
    print("  - data/processed/cleaned_transactions.csv")
    print("  - data/processed/customer_segments.csv")
    print("  - data/processed/detected_anomalies.csv")
    print("  - data/processed/*.png (graphiques)")
    print("  - excel/compliance_template.xlsx")
    print("\nPour visualiser les résultats, consultez les fichiers dans data/processed/")
    print("Pour l'analyse interactive, utilisez: jupyter notebook notebooks/analysis.ipynb")


if __name__ == "__main__":
    main()
