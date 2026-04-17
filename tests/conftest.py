import pytest
import pandas as pd
import numpy as np

@pytest.fixture
def sample_data():
    np.random.seed(42)
    return pd.DataFrame({
        "Client_ID": range(1, 201),
        "Age": np.random.randint(20, 70, 200),
        "Depense": np.random.randint(300, 6000, 200),
        "Frequence": np.random.randint(1, 25, 200),
        "Segment": np.random.randint(0, 3, 200),
        "Recency": np.random.randint(1, 120, 200)
    })