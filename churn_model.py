import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score


class ChurnModel:
    """
    Modèle de prédiction du churn client.
    Supporte RandomForest, GradientBoosting et LogisticRegression.
    """

    def __init__(self, model_type: str = "random_forest"):
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.accuracy = 0.0

        # Variables utilisées
        self.features = ["Age", "Depense", "Frequence", "Segment"]

    # ===============================
    # CHOIX DU MODÈLE
    # ===============================
    def _build_model(self):
        if self.model_type == "random_forest":
            return RandomForestClassifier(
                n_estimators=100,
                max_depth=5,
                random_state=42
            )

        elif self.model_type == "gradient_boosting":
            return GradientBoostingClassifier(
                n_estimators=100,
                random_state=42
            )

        else:
            return LogisticRegression(
                max_iter=1000,
                random_state=42
            )

    # ===============================
    # ENTRAINEMENT + PRÉDICTION
    # ===============================
    def fit_predict(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Entraîne le modèle et ajoute :
        - Churn (0/1)
        - Risque_Churn (probabilité)
        - Risque_Label (Faible / Moyen / Élevé)
        """

        # 🎯 Création de la variable cible (simulation réaliste)
        data["Churn"] = np.where(
            (data["Frequence"] < 5) & (data["Depense"] < 1500),
            1,
            0
        )

        X = data[self.features]
        y = data["Churn"]

        # 🔄 Normalisation
        X_scaled = self.scaler.fit_transform(X)

        # 🔀 Split train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled,
            y,
            test_size=0.2,
            random_state=42,
            stratify=y
        )

        # 🤖 Entraînement
        self.model = self._build_model()
        self.model.fit(X_train, y_train)

        # 📊 Évaluation
        y_pred = self.model.predict(X_test)
        self.accuracy = accuracy_score(y_test, y_pred)

        # 📈 Probabilité de churn
        data["Risque_Churn"] = self.model.predict_proba(X_scaled)[:, 1]

        # 🏷️ Catégorisation du risque
        data["Risque_Label"] = pd.cut(
            data["Risque_Churn"],
            bins=[0, 0.3, 0.7, 1.0],
            labels=["Faible", "Moyen", "Élevé"]
        )

        return data

    # ===============================
    # IMPORTANCE DES VARIABLES
    # ===============================
    def get_feature_importance(self) -> pd.DataFrame:
        """
        Retourne l'importance des variables utilisées dans le modèle.
        """

        if self.model is None:
            return pd.DataFrame()

        if hasattr(self.model, "feature_importances_"):
            importances = self.model.feature_importances_
        else:
            importances = np.abs(self.model.coef_[0])

        labels = ["Âge", "Dépense", "Fréquence", "Segment"]

        df = pd.DataFrame({
            "Variable": labels,
            "Importance": importances
        })

        return df.sort_values(by="Importance", ascending=True)

    # ===============================
    # PRÉDICTION INDIVIDUELLE
    # ===============================
    def predict_single(
        self,
        age: int,
        depense: float,
        frequence: int,
        segment: int
    ) -> float:
        """
        Prédit le risque de churn pour un seul client.
        """

        if self.model is None:
            return 0.0

        X = self.scaler.transform([[age, depense, frequence, segment]])
        return self.model.predict_proba(X)[0][1]