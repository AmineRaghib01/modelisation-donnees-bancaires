# Modélisation de Données Bancaires

Projet de nettoyage et modélisation de données transactionnelles bancaires pour audit de conformité, incluant l'analyse exploratoire, la segmentation client et la détection d'anomalies.

## 📋 Description du Projet

Ce projet comprend :
- **Nettoyage et modélisation de données** via SQL et Excel avancé pour un audit de conformité
- **Analyse exploratoire complète** en Python pour segmenter la clientèle
- **Détection d'anomalies financières** à l'aide de techniques d'apprentissage automatique

## 🗂️ Structure du Projet

```
.
├── data/
│   ├── raw/              # Données brutes
│   ├── processed/         # Données traitées
│   └── sample/            # Données d'exemple
├── sql/
│   ├── 01_data_cleaning.sql
│   ├── 02_data_modeling.sql
│   └── 03_compliance_audit.sql
├── python/
│   ├── exploratory_analysis.py
│   ├── customer_segmentation.py
│   ├── anomaly_detection.py
│   └── utils.py
├── excel/
│   └── compliance_template.xlsx
├── notebooks/
│   └── analysis.ipynb
├── requirements.txt
└── README.md
```

## 🚀 Installation

1. Cloner le repository :
```bash
git clone <votre-repo-url>
cd cv-projet
```

2. Créer un environnement virtuel :
```bash
python -m venv venv
```

3. Activer l'environnement virtuel :
- Windows: `venv\Scripts\activate`
- Linux/Mac: `source venv/bin/activate`

4. Installer les dépendances :
```bash
pip install -r requirements.txt
```

## 📊 Utilisation

### 1. Préparation des données

Placez vos fichiers de données dans le dossier `data/raw/` ou utilisez les données d'exemple générées.

### 2. Nettoyage SQL

Exécutez les scripts SQL dans l'ordre :
```bash
# Dans votre client SQL (MySQL, PostgreSQL, etc.)
source sql/01_data_cleaning.sql
source sql/02_data_modeling.sql
source sql/03_compliance_audit.sql
```

### 3. Analyse Python

```bash
# Analyse exploratoire
python python/exploratory_analysis.py

# Segmentation client
python python/customer_segmentation.py

# Détection d'anomalies
python python/anomaly_detection.py
```

### 4. Analyse avec Jupyter

```bash
jupyter notebook notebooks/analysis.ipynb
```

## 📈 Fonctionnalités

### SQL
- Nettoyage de données transactionnelles
- Modélisation de schéma de base de données
- Requêtes d'audit de conformité

### Python
- Analyse exploratoire des données (EDA)
- Segmentation de clientèle (K-means, RFM)
- Détection d'anomalies (Isolation Forest, Local Outlier Factor)

### Excel
- Modèles de rapports de conformité
- Tableaux de bord interactifs

## 🔍 Résultats Attendus

- Base de données nettoyée et modélisée
- Segments de clientèle identifiés
- Anomalies financières détectées
- Rapports d'audit de conformité générés

## 📝 Notes

- Les données sensibles doivent être anonymisées avant le traitement
- Adapter les scripts SQL selon votre SGBD (MySQL, PostgreSQL, SQL Server)
- Les paramètres de détection d'anomalies peuvent nécessiter un ajustement selon vos données

## 👤 Auteur

Projet réalisé pour démonstration de compétences en modélisation de données bancaires.

## 📄 Licence

Ce projet est à des fins éducatives et de démonstration.
