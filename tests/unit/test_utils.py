from utils import calculate_ltv

def test_calculate_ltv(sample_data):
    df = calculate_ltv(sample_data.copy())
    assert "LTV" in df.columns
    assert (df["LTV"] >= 0).all()