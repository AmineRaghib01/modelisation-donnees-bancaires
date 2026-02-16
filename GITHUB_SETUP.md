# Instructions pour pousser le projet sur GitHub

## Étapes pour publier sur GitHub

1. **Créer un nouveau repository sur GitHub**
   - Allez sur https://github.com/new
   - Donnez un nom à votre repository (ex: `banking-data-modeling`)
   - Ne cochez PAS "Initialize with README" (nous avons déjà un README)
   - Cliquez sur "Create repository"

2. **Connecter votre repository local à GitHub**
   ```bash
   git remote add origin https://github.com/VOTRE_USERNAME/VOTRE_REPO_NAME.git
   ```

3. **Pousser le code sur GitHub**
   ```bash
   git branch -M main
   git push -u origin main
   ```

## Notes importantes

- Le dossier `venv/` est ignoré par `.gitignore` (normal, ne doit pas être versionné)
- Les fichiers de données dans `data/raw/` sont ignorés (pour éviter de versionner de gros fichiers)
- Les fichiers générés dans `data/processed/` peuvent être versionnés ou ignorés selon vos besoins

## Structure du projet sur GitHub

Le projet contient:
- ✅ Scripts SQL pour le nettoyage et la modélisation
- ✅ Scripts Python pour l'analyse exploratoire, segmentation et détection d'anomalies
- ✅ Template Excel pour l'audit de conformité
- ✅ Notebook Jupyter pour l'analyse interactive
- ✅ Documentation complète (README.md)
- ✅ Données d'exemple générées

## Commandes utiles

```bash
# Voir l'état du repository
git status

# Voir les fichiers suivis
git ls-files

# Ajouter des modifications
git add .
git commit -m "Description des modifications"

# Pousser vers GitHub
git push origin main
```
