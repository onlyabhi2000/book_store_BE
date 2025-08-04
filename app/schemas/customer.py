# app/schemas/customer.py
# from pydantic import BaseModel, EmailStr, ConfigDict

# class CustomerCreate(BaseModel):
#     name: str
#     email: EmailStr
#     phone: str
#     address: str

# class CustomerUpdate(BaseModel):
#     name: str | None = None
#     email: EmailStr | None = None
#     phone: str | None = None
#     address: str | None = None

# class CustomerResponse(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     name: str
#     email: EmailStr
#     phone: str
#     address: str


from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional

# -------------------------
# Register & Login Schemas
# -------------------------

class CustomerRegister(BaseModel):
    name: str
    email: EmailStr
    phone: str
    address: Optional[str] = None
    password: str


class CustomerLogin(BaseModel):
    email: EmailStr
    password: str


# -------------------------
# Update & Response Schemas
# -------------------------

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None


class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    phone: str
    address: Optional[str] = None
