from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class InternalTickets(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: str
    priority: str
    customer_id:int
    customer_email: str
    customer_name: Optional[str]
    customer_company: Optional[str]
    
