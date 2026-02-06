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
    

class TicketPayload(BaseModel):
    title: str
    description: str | None = None
    priority: Optional[str] = "Low"
    email:str

class CreateTicketRequest(BaseModel):
    payload: TicketPayload
    hubspot_contact_id: str  | None = None  
