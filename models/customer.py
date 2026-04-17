from dataclasses import dataclass
from typing import Optional

@dataclass
class Customer:
    Client_ID: int
    Age: int
    Depense: float
    Frequence: int
    Recency: int
    Segment_Label: str
    Risque_Churn: float
    RFM_Score: int
    LTV: Optional[float] = None
    Customer_Type: str = "Standard"