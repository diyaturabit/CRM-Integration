from pydantic import BaseModel

class InternalCustomer(BaseModel):
    id:int
    name:str
    email:str
    company:str
    # age:int
