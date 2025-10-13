# Este modulo contiene los esquemas de validación para los objetos de la base de datos

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# Usuarios del Sistema
class UserCreate(BaseModel):
    """Class UserCreate."""
    username: str
    email: EmailStr
    password: str    

class UserOut(BaseModel):
    """Class UserOut."""
    id:int
    username: str
    email: EmailStr
    role: str

    class Config:
        """Class Config."""
        from_attributes = True


# Contextos creados por el usuario para Petroil-GPT
class ContextCreate(BaseModel):
    """Class ContextCreate."""
    name: str
    description: Optional[str] = None

class ContextUpdate(BaseModel):
    """Class ContextUpdate."""
    name: Optional[str] = None
    description: Optional[str] = None

class ContextOut(BaseModel):
    """Class ContextOut."""
    id: int
    name: str
    description: Optional[str] = None
    created_at: datetime

    class Config:
        """Class Config."""
        orm_mode = True
        from_attributes = True


# Esquemas Generados dinámicamente por el usuario para formatos de OCR 
class SchemaCreate(BaseModel):
    """Class SchemaCreate."""
    name: str
    description: Optional[str] = None
    schema_data: str

class SchemaUpdate(BaseModel):
    """Class SchemaUpdate."""
    name: Optional[str] = None
    description: Optional[str] = None
    schema_data: Optional[str] = None

class SchemaOut(BaseModel):
    """Class SchemaOut."""
    id: int
    name: str
    description: Optional[str] = None
    schema_data: str
    created_at: datetime

    class Config:
        """Class Config."""
        orm_mode = True
        from_attributes = True
