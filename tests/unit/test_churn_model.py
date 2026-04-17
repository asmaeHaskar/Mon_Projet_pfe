import pytest
from churn_model import ChurnModel

def test_churn_model_fit_predict(sample_data):
    model = ChurnModel(model_type="random_forest")
    result = model.fit_predict(sample_data.copy())
    
    assert "Churn" in result.columns
    assert "Risque_Churn" in result.columns
    assert "Risque_Label" in result.columns
    assert 0 <= result["Risque_Churn"].max() <= 1
    assert model.accuracy > 0.0

def test_predict_single(sample_data):
    model = ChurnModel()
    model.fit_predict(sample_data.copy())
    
    risk = model.predict_single(age=35, depense=2500, frequence=12, segment=1)
    assert 0 <= risk <= 1