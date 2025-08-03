from pydantic import BaseModel, EmailStr
from enum import Enum

# Role enum
class Role(str, Enum):
    doctor = "doctor"
    patient = "patient"

# Schema for user registration
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: Role

# Schema for login
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Schema for JWT token response
class Token(BaseModel):
    access_token: str
    token_type: str

# Output schema for user (for response)
class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: Role

    class Config:
        orm_mode = True
from pydantic import BaseModel
from datetime import datetime

# ✅ Used when a patient wants to create an appointment
class AppointmentCreate(BaseModel):
    doctor_id: int

# ✅ Used to return appointment info in API responses
class AppointmentOut(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    status: str
    timestamp: datetime

    class Config:
        orm_mode = True
