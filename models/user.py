from dataclasses import dataclass
from datetime import datetime

@dataclass
class User:
    id: int
    username: str
    role: str = "admin"
    created_at: str = datetime.now().isoformat()
    
    def to_dict(self):
        return self.__dict__