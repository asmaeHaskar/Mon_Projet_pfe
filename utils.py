import pandas as pd
import numpy as np
from datetime import datetime

def calculate_ltv(df: pd.DataFrame) -> pd.DataFrame:
    """Calcul du Lifetime Value (LTV) - Version sécurisée"""
    df = df.copy()
    
    # Si la colonne Risque_Churn n'existe pas encore, on met une valeur par défaut
    if "Risque_Churn" not in df.columns:
        df["Risque_Churn"] = 0.3  # valeur moyenne neutre
    
    # Calcul du LTV
    df["LTV"] = df["Depense"] * df["Frequence"] * 2.8 * (1 - df["Risque_Churn"])
    
    # Évite les valeurs négatives ou aberrantes
    df["LTV"] = df["LTV"].clip(lower=0)
    
    return df


def detect_outliers(df: pd.DataFrame, column: str, threshold=1.5):
    """Détection simple d'outliers"""
    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - threshold * IQR
    upper = Q3 + threshold * IQR
    return df[(df[column] < lower) | (df[column] > upper)]


def format_number(n):
    """Formatage propre des nombres"""
    return f"{n:,.0f}"


print("✅ utils.py chargé avec succès")