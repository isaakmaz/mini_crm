from pydantic import BaseModel
from typing import Optional

# --- Данные НА ВХОД (Request) ---

class OperatorCreate(BaseModel):
    name: str
    load_limit: int = 10

class SourceCreate(BaseModel):
    name: str

class ConfigCreate(BaseModel):
    operator_id: int
    weight: int

class InteractionCreate(BaseModel):
    external_lead_id: str  # Email или ID клиента
    source_id: int
    content: Optional[str] = None

# --- Данные НА ВЫХОД (Response) ---

class OperatorOut(BaseModel):
    id: int
    name: str
    load_limit: int
    is_active: bool
    
    class Config:
        from_attributes = True  
        
class InteractionOut(BaseModel):
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int]  
    status: str = "created"

    class Config:
        from_attributes = True