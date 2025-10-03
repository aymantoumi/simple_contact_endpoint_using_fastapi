from pydantic import BaseModel

class ContactCreate(BaseModel):
    first_name: str
    last_name: str
    email: str
    phone_number: str
    message: str