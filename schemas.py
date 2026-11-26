from pydantic import BaseModel
from typing import Optional

class OrderCreate(BaseModel):
    customer_name: str
    product_description: str
    status: Optional[str] = "Pending"

class OrderUpdate(BaseModel):
    customer_name: Optional[str] = None
    product_description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None