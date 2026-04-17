# ========================================================
# segmentation.py - Version Stable et Compatible
# ========================================================

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

# ===============================
# CONFIGURATION DES SEGMENTS
# ===============================
SEGMENT_NAMES = {
    0: "Premium",
    1: "Régulier",
    2: "Occasionnel"
}

SEGMENT_COLORS = {
    "Premium": "#c8ff00",
    "Régulier": "#ffa040",
    "Occasionnel": "#ff4b6e"
}

SEGMENT_DESCRIPTIONS = {
    "Premium": "Clients haut de gamme : forte valeur et haute fidélité",
    "Régulier": "Clients stables avec une consommation régulière",
    "Occasionnel": "Clients sporadiques à faible engagement"
}


# ===============================
# SEGMENTATION PRINCIPALE (RFM)
# ===============================
def segment_clients(data: pd.DataFrame, n_clusters: int = 3) -> pd.DataFrame:
    """Segmentation RFM avancée avec KMeans"""
    df = data.copy()
   
    # Simulation réaliste de Recency (jours depuis dernier achat)
    np.random.seed(42)
    df["Recency"] = np.random.randint(1, 120, size=len(df))
   
    # Calcul des scores RFM
    df["R_Score"] = pd.qcut(df["Recency"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
    df["F_Score"] = pd.qcut(df["Frequence"], 5, labels=[1, 2, 3, 4, 5]).astype(int)
    df["M_Score"] = pd.qcut(df["Depense"], 5, labels=[1, 2, 3, 4, 5]).astype(int)
   
    df["RFM_Score"] = df["R_Score"] + df["F_Score"] + df["M_Score"]
   
    # Features pour le clustering
    features = ["Depense", "Frequence", "Recency"]
    X = df[features].copy()
   
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
   
    # KMeans
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df["Segment"] = kmeans.fit_predict(X_scaled)
   
    # Réordonner les segments (Premium en premier)
    seg_order = df.groupby("Segment")["Depense"].mean().sort_values(ascending=False).index
    mapping = {old: new for new, old in enumerate(seg_order)}
   
    df["Segment"] = df["Segment"].map(mapping)
    df["Segment_Label"] = df["Segment"].map(SEGMENT_NAMES)
   
    return df


# ===============================
# FONCTIONS OBLIGATOIRES POUR app.py
# ===============================
def get_segment_labels(data: pd.DataFrame) -> dict:
    """Retourne le mapping segment -> label"""
    return dict(zip(data["Segment"], data["Segment_Label"]))


def get_segment_info() -> pd.DataFrame:
    """Informations sur les segments"""
    return pd.DataFrame({
        "Segment": list(SEGMENT_NAMES.values()),
        "Couleur": list(SEGMENT_COLORS.values()),
        "Description": list(SEGMENT_DESCRIPTIONS.values())
    })


def compute_radar_data(data: pd.DataFrame) -> dict:
    """Données enrichies pour le radar chart"""
    result = {}
    segments = data["Segment_Label"].unique()

    def normalize(series):
        mn, mx = data[series].min(), data[series].max()
        if mx == mn:
            return {seg: 50.0 for seg in segments}
        val = ((data.groupby("Segment_Label")[series].mean() - mn) / (mx - mn)) * 100
        return {k: round(float(v), 1) for k, v in val.to_dict().items()}

    dep = normalize("Depense")
    freq = normalize("Frequence")
    age = normalize("Age")
    rfm = normalize("RFM_Score")

    retention = {}
    volume = {}
    seg_counts = data["Segment_Label"].value_counts()
    max_count = seg_counts.max()

    for seg in segments:
        seg_data = data[data["Segment_Label"] == seg]
        retention[seg] = round((1 - seg_data["Risque_Churn"].mean()) * 100, 1)
        volume[seg] = round((seg_counts[seg] / max_count) * 100, 1)

    categories = ["Dépense", "Fréquence", "Âge", "Rétention", "Volume", "RFM Score"]

    for seg in segments:
        result[seg] = [
            dep.get(seg, 50),
            freq.get(seg, 50),
            age.get(seg, 50),
            retention.get(seg, 50),
            volume.get(seg, 50),
            rfm.get(seg, 50)
        ]

    return {"data": result, "categories": categories}


def get_segment_profiles(data: pd.DataFrame) -> pd.DataFrame:
    """Profil détaillé de chaque segment"""
    profiles = data.groupby("Segment_Label").agg(
        Nb_Clients=("Client_ID", "count"),
        Pourcentage=("Client_ID", lambda x: round(len(x)/len(data)*100, 1)),
        Age_Moyen=("Age", "mean"),
        Depense_Moy=("Depense", "mean"),
        Frequence_Moy=("Frequence", "mean"),
        Recency_Moy=("Recency", "mean"),
        RFM_Score_Moy=("RFM_Score", "mean"),
        Risque_Churn_Moy=("Risque_Churn", "mean"),
        Taux_Churn=("Churn", "mean") if "Churn" in data.columns else ("Risque_Churn", "mean")
    ).round(2)
    return profiles


# Fonctions supplémentaires utiles
def get_vip_clients(data: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Retourne les meilleurs clients VIP"""
    return data.nlargest(top_n, "RFM_Score")[
        ["Client_ID", "Segment_Label", "Depense", "Frequence", "Recency", "RFM_Score", "Risque_Churn"]
    ]


def evaluate_clustering(data: pd.DataFrame) -> dict:
    """Évalue la qualité du clustering"""
    features = ["Depense", "Frequence", "Recency"]
    X = StandardScaler().fit_transform(data[features])
    
    scores = {}
    for k in range(2, 7):
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X)
        score = silhouette_score(X, labels)
        scores[k] = round(score, 3)
    
    best_k = max(scores, key=scores.get)
    
    return {
        "silhouette_scores": scores,
        "recommended_clusters": best_k,
        "best_score": scores[best_k]
    }


print("✅ segmentation.py chargé avec succès (version stable)")