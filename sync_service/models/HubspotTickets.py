from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class HubspotTicket(BaseModel):
    subject: str
    content: Optional[str] = None
    hs_pipeline: str
    hs_pipeline_stage: str
    hs_ticket_priority: str
    internal_ticket_id: Optional[str] 
    