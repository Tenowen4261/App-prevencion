# backend/app/schemas.py
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

# Reporte
class ReporteCreate(BaseModel):
    fecha: Optional[datetime] = None
    latitud: float
    longitud: float
    tipo: str
    descripcion: Optional[str] = None
    imagen_url: Optional[str] = None

class ReporteOut(ReporteCreate):
    id: int
    usuario_id: int
    fecha: Optional[datetime]

    class Config:
        orm_mode = True

# Usuario / Auth
class UsuarioCreate(BaseModel):
    nombre: str
    correo: EmailStr
    contraseña: str

class UsuarioOut(BaseModel):
    id: int
    nombre: str
    correo: EmailStr
    rol: str

    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    user_id: int

class TokenData(BaseModel):
    user_id: Optional[int] = None
    role: Optional[str] = None
