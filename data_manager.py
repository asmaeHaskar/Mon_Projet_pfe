import numpy as np
import pandas as pd
import io
from datetime import datetime
import json
from pathlib import Path


# ===============================
# CONFIGURATION GLOBALE
# ===============================
REQUIRED_COLUMNS = {"Client_ID", "Age", "Depense", "Frequence"}
EXPECTED_DTYPES = {
    "Client_ID": "numeric",
    "Age": "numeric",
    "Depense": "numeric",
    "Frequence": "numeric"
}

# ===============================
# GÉNÉRATION DE DONNÉES DÉMO AVANCÉE
# ===============================
def generate_demo_data(n_clients: int = 200) -> pd.DataFrame:
    """Génère des données de démonstration très réalistes avec profils riches."""
    np.random.seed(42)
    
    # Distribution plus réaliste
    n_premium = int(n_clients * 0.25)
    n_regular = int(n_clients * 0.45)
    n_occasional = n_clients - n_premium - n_regular

    # Premium
    seg1 = pd.DataFrame({
        "Age": np.random.normal(42, 8, n_premium).astype(int).clip(28, 68),
        "Depense": np.random.normal(4200, 800, n_premium).astype(int).clip(2500, 7500),
        "Frequence": np.random.normal(15, 3, n_premium).astype(int).clip(10, 25),
    })

    # Régulier
    seg2 = pd.DataFrame({
        "Age": np.random.normal(38, 12, n_regular).astype(int).clip(22, 70),
        "Depense": np.random.normal(2200, 600, n_regular).astype(int).clip(1200, 3800),
        "Frequence": np.random.normal(9, 2.5, n_regular).astype(int).clip(5, 14),
    })

    # Occasionnel
    seg3 = pd.DataFrame({
        "Age": np.random.normal(35, 15, n_occasional).astype(int).clip(18, 75),
        "Depense": np.random.normal(650, 400, n_occasional).astype(int).clip(80, 1400),
        "Frequence": np.random.normal(3, 1.8, n_occasional).astype(int).clip(1, 6),
    })

    data = pd.concat([seg1, seg2, seg3], ignore_index=True)
    data = data.sample(frac=1, random_state=42).reset_index(drop=True)
    
    data["Client_ID"] = range(1, n_clients + 1)
    
    # Ajout de colonnes enrichies
    data["Recency"] = np.random.randint(1, 120, n_clients)
    data["Dernier_Achat"] = pd.to_datetime(datetime.now()) - pd.to_timedelta(data["Recency"], unit='d')
    
    return data[["Client_ID", "Age", "Depense", "Frequence", "Recency", "Dernier_Achat"]]


# ===============================
# VALIDATION AVANCÉE
# ===============================
def validate_uploaded_data(df: pd.DataFrame) -> tuple[bool, str, dict]:
    """Validation complète et intelligente du fichier uploadé."""
    report = {"errors": [], "warnings": [], "info": []}
    
    # Vérification colonnes requises
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        report["errors"].append(f"Colonnes manquantes : {missing}")
        return False, f"Colonnes manquantes : {missing}", report

    # Vérification types numériques
    for col in ["Age", "Depense", "Frequence"]:
        if not pd.api.types.is_numeric_dtype(df[col]):
            report["errors"].append(f"La colonne '{col}' doit être numérique")
    
    # Vérification valeurs logiques
    if (df["Age"] < 18).any() or (df["Age"] > 90).any():
        report["warnings"].append("Âges hors plage réaliste (18-90 ans)")
    
    if (df["Depense"] < 0).any() or (df["Frequence"] < 0).any():
        report["errors"].append("Valeurs négatives détectées (Dépense/Frequence)")

    if len(report["errors"]) > 0:
        return False, "Erreurs critiques détectées", report
    
    report["info"].append(f"{len(df)} clients chargés avec succès")
    return True, "OK", report


# ===============================
# NETTOYAGE ET ENRICHISSEMENT
# ===============================
def enrich_data(df: pd.DataFrame) -> pd.DataFrame:
    """Enrichit automatiquement les données avec de nouvelles colonnes intelligentes."""
    df = df.copy()
    
    # Recency (si non présent)
    if "Recency" not in df.columns:
        np.random.seed(42)
        df["Recency"] = np.random.randint(1, 150, len(df))
    
    # RFM basique
    if "RFM_Score" not in df.columns:
        r = pd.qcut(df["Recency"], 5, labels=[5,4,3,2,1]).astype(int)
        f = pd.qcut(df["Frequence"], 5, labels=[1,2,3,4,5]).astype(int)
        m = pd.qcut(df["Depense"], 5, labels=[1,2,3,4,5]).astype(int)
        df["RFM_Score"] = r + f + m
    
    # Catégorie d'âge
    df["Age_Group"] = pd.cut(df["Age"], 
                            bins=[0, 25, 35, 45, 60, 100],
                            labels=["Jeune", "Jeune Adulte", "Adulte", "Senior", "Retraité"])
    
    # Niveau de valeur client
    df["Client_Value"] = pd.qcut(df["Depense"], 4, labels=["Bas", "Moyen", "Élevé", "Premium"])
    
    # Date du dernier achat simulée
    if "Dernier_Achat" not in df.columns:
        df["Dernier_Achat"] = pd.to_datetime(datetime.now()) - pd.to_timedelta(df["Recency"], unit='d')
    
    return df


# ===============================
# CHARGEMENT PRINCIPAL
# ===============================
def load_data(source: str = "demo", uploaded_file=None) -> pd.DataFrame:
    """Charge et prépare les données avec enrichissement automatique."""
    if source == "upload" and uploaded_file is not None:
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith(('.xls', '.xlsx')):
                df = pd.read_excel(uploaded_file)
            else:
                raise ValueError("Format non supporté. Utilisez CSV ou Excel.")
            
            valid, msg, report = validate_uploaded_data(df)
            if not valid:
                raise ValueError(msg)
            
            df = enrich_data(df)
            print(f"✅ Upload réussi - {len(df)} clients | Enrichi avec RFM, Age_Group, etc.")
            return df
            
        except Exception as e:
            raise ValueError(f"Erreur lors du chargement : {str(e)}")
    
    # Mode démo
    df = generate_demo_data(n_clients=250)  # Plus de clients pour plus de réalisme
    df = enrich_data(df)
    return df


# ===============================
# FONCTIONS SUPPLÉMENTAIRES UTILES
# ===============================
def get_data_summary(df: pd.DataFrame) -> dict:
    """Retourne un résumé complet des données."""
    return {
        "total_clients": len(df),
        "date_generation": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "avg_depense": round(df["Depense"].mean(), 2),
        "avg_frequence": round(df["Frequence"].mean(), 2),
        "avg_age": round(df["Age"].mean(), 1),
        "total_revenue": round(df["Depense"].sum(), 2),
        "age_groups": df["Age_Group"].value_counts().to_dict(),
        "value_distribution": df["Client_Value"].value_counts().to_dict()
    }


def detect_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """Détecte les clients atypiques (anomalies)."""
    # Clients avec dépense très élevée ou très faible par rapport à la fréquence
    df["Depense_per_Freq"] = df["Depense"] / (df["Frequence"] + 1)
    threshold_high = df["Depense_per_Freq"].quantile(0.95)
    threshold_low = df["Depense_per_Freq"].quantile(0.05)
    
    anomalies = df[
        (df["Depense_per_Freq"] > threshold_high) | 
        (df["Depense_per_Freq"] < threshold_low)
    ].copy()
    return anomalies


def save_upload_history(uploaded_file, df: pd.DataFrame):
    """Sauvegarde l'historique des uploads (optionnel - pour évolution future)."""
    history = {
        "filename": uploaded_file.name,
        "upload_date": datetime.now().isoformat(),
        "rows": len(df),
        "columns": list(df.columns)
    }
    # Tu peux sauvegarder dans un fichier JSON plus tard
    Path("upload_history.json").write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding='utf-8')


# ===============================
# FONCTION DE SAUVEGARDE (améliorée)
# ===============================
def save_uploaded_data(file) -> pd.DataFrame:
    """Lit et retourne le DataFrame depuis un fichier uploadé."""
    content = file.read()
    if file.name.endswith('.csv'):
        return pd.read_csv(io.BytesIO(content))
    elif file.name.endswith(('.xls', '.xlsx')):
        return pd.read_excel(io.BytesIO(content))
    else:
        raise ValueError("Format de fichier non supporté")