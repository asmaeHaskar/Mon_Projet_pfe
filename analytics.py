import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from utils import calculate_ltv

class AdvancedAnalytics:
    def predict_future_ltv(self, data: pd.DataFrame):
        df = calculate_ltv(data)
        features = ["Age", "Depense", "Frequence", "Recency", "Risque_Churn"]
        X = df[features]
        y = df["LTV"]
        
        model = RandomForestRegressor(n_estimators=200, random_state=42)
        model.fit(X, y)
        df["Predicted_LTV"] = model.predict(X)
        return df, model

analytics = AdvancedAnalytics()