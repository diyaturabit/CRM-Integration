from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class HubspotTicket(BaseModel):
    subject: str
    content: Optional[str] = None
    hs_pipeline: str   # must be real pipeline ID
    hs_pipeline_stage: str 
     
def parse_created_at(dt_str: str):
    return datetime.strptime(dt_str, "%a, %d %b %Y %H:%M:%S GMT")