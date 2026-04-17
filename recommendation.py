import numpy as np
import pandas as pd
from collections import Counter


CATALOGUE = [
    "Lait", "Pain", "Fromage", "Jus d'orange", "Café", "Pâtes", "Riz",
    "Yaourt", "Beurre", "Œufs", "Thé vert", "Miel", "Granola", "Saumon",
    "Poulet", "Légumes bio", "Fruits secs", "Chocolat noir", "Eau minérale", "Vin"
]

# Produits préférés par segment
SEGMENT_PREFERENCES = {
    0: ["Saumon", "Vin", "Chocolat noir", "Fromage", "Fruits secs"],   # Premium
    1: ["Poulet", "Pâtes", "Riz", "Yaourt", "Café"],                   # Régulier
    2: ["Pain", "Lait", "Œufs", "Thé vert", "Beurre"],                 # Occasionnel
}


class RecommendationEngine:
    """Moteur de recommandation basé sur le filtrage collaboratif par segment."""

    def generate_purchase_history(self, data: pd.DataFrame) -> pd.DataFrame:
        """Génère un historique d'achats cohérent par segment."""
        np.random.seed(42)

        achats = []
        for _, row in data.iterrows():
            segment = int(row["Segment"])
            preferred = SEGMENT_PREFERENCES.get(segment, [])
            others = [p for p in CATALOGUE if p not in preferred]

            # 60% produits préférés du segment, 40% aléatoires
            n_total = np.random.randint(3, 7)
            n_pref = max(1, int(n_total * 0.6))
            n_other = n_total - n_pref

            selected_pref = list(np.random.choice(preferred, size=min(n_pref, len(preferred)), replace=False))
            selected_other = list(np.random.choice(others, size=min(n_other, len(others)), replace=False))

            achats.append(selected_pref + selected_other)

        data["Achats"] = achats
        return data

    def recommend(self, data: pd.DataFrame, client_id: int, method: str = "collaborative", top_n: int = 5) -> list:
        """
        Recommande des produits pour un client.
        method: 'collaborative' (basé sur segment) ou 'popularity' (top global)
        """
        client = data[data["Client_ID"] == client_id]
        if client.empty:
            return []

        client_segment = int(client.iloc[0]["Segment"])
        client_achats = set(client.iloc[0]["Achats"])

        if method == "collaborative":
            # Produits achetés par les pairs du même segment
            similar = data[data["Segment"] == client_segment]
            all_products = [p for achats in similar["Achats"] for p in achats]
            freq = Counter(all_products)

            # Exclure les produits déjà achetés et trier par fréquence
            recommendations = [
                prod for prod, _ in freq.most_common()
                if prod not in client_achats
            ]

        else:  # popularity
            all_products = [p for achats in data["Achats"] for p in achats]
            freq = Counter(all_products)
            recommendations = [
                prod for prod, _ in freq.most_common()
                if prod not in client_achats
            ]

        return recommendations[:top_n]

    def get_global_stats(self, data: pd.DataFrame) -> pd.DataFrame:
        """Retourne les statistiques globales des produits."""
        all_products = [p for achats in data["Achats"] for p in achats]
        freq = Counter(all_products)
        return pd.DataFrame(freq.items(), columns=["Produit", "Achats"]).sort_values("Achats", ascending=False)
