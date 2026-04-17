# ◈ FidélityIQ — Customer Intelligence Platform

Refonte complète du dashboard de fidélisation client. Version 2.0.

## 🚀 Lancement rapide

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 📁 Structure du projet

```
fidelisation/
├── app.py              # Application principale Streamlit
├── data_manager.py     # Chargement données (démo + CSV upload)
├── segmentation.py     # KMeans normalisé + radar chart
├── churn_model.py      # RandomForest + feature importance
├── recommendation.py   # Moteur collaboratif par segment
├── reporting.py        # Export Excel (multi-feuilles) + PDF
└── requirements.txt
```

## ✨ Nouvelles fonctionnalités v2.0

### 📂 Données
- Import CSV personnalisé (validation automatique des colonnes)
- 200 clients de démo avec 3 profils réalistes

### 🧩 Segmentation
- KMeans avec normalisation StandardScaler
- Labels intelligents (Premium / Régulier / Occasionnel)
- Radar chart comparatif par segment
- Filtres interactifs

### ⚠️ Churn & Risque
- **RandomForestClassifier** (remplace la régression logistique)
- Accuracy du modèle affichée
- Feature importance visualisée
- Seuils de risque colorés (rouge / orange / vert)
- **Simulateur d'impact** : tester l'effet d'actions marketing

### 💡 Recommandations
- Moteur collaboratif par segment
- Score de pertinence par produit
- Catalogue de 20 produits avec préférences par segment
- Statistiques globales des achats

### 📊 Export
- **Excel multi-feuilles** : données, segments, top risque, KPIs
- **PDF structuré** : résumé exécutif + recommandations stratégiques

### 🎨 Interface
- Design sombre premium (noir + vert électrique)
- Typographie Syne + DM Sans (Google Fonts)
- Graphiques Plotly interactifs (remplace matplotlib)
- Métriques colorées, cartes avec bordures, hover states

## 📋 Format CSV attendu

| Client_ID | Age | Depense | Frequence |
|-----------|-----|---------|-----------|
| 1         | 34  | 2500    | 12        |
| 2         | 45  | 800     | 3         |
