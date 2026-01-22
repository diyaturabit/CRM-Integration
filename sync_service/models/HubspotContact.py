from pydantic import BaseModel,EmailStr
from typing import Optional

class HubspotContact(BaseModel):
    email:EmailStr
    firstname:str
    company:str
    # age:Optional[int]
