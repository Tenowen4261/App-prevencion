# backend/app/models.py
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base
from pydantic import BaseModel
from typing import Optional

# ────────────────────────────────
# MODELOS SQLALCHEMY
# ────────────────────────────────

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    correo = Column(String(100), unique=True, nullable=False)
    contraseña = Column(String(200), nullable=False)  # hashed password
    rol = Column(String(50), nullable=False, default="usuario")  # admin, moderador, usuario

    reportes = relationship("Reporte", back_populates="usuario")


class Reporte(Base):
    __tablename__ = "reportes"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    fecha = Column(DateTime, default=datetime.utcnow)
    latitud = Column(Float, nullable=False)
    longitud = Column(Float, nullable=False)
    tipo = Column(String, nullable=False)
    descripcion = Column(String, nullable=True)
    foto = Column(String, nullable=True)

    usuario = relationship("Usuario", back_populates="reportes")


class Alerta(Base):
    __tablename__ = "alertas"

    id = Column(Integer, primary_key=True, index=True)
    mensaje = Column(Text, nullable=False)
    tipo = Column(String(50), nullable=False)
    latitud = Column(Float)
    longitud = Column(Float)
    fecha = Column(DateTime, default=datetime.utcnow)


class PreferenciaUsuario(Base):
    __tablename__ = "preferencias_usuarios"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    recibir_alertas = Column(Boolean, default=True)
    zonas_interes = Column(Text)


# ────────────────────────────────
# MODELOS Pydantic (para entrada y salida de datos)
# ────────────────────────────────

class ReporteCreate(BaseModel):
    usuario_id: int
    tipo: str
    descripcion: str
    latitud: float
    longitud: float
    foto: Optional[str] = None


class ReporteOut(ReporteCreate):
    id: int
    fecha: datetime

    class Config:
        orm_mode = True


class UsuarioCreate(BaseModel):
    nombre: str
    correo: str
    contraseña: str


class UsuarioOut(BaseModel):
    id: int
    nombre: str
    correo: str
    rol: str

    class Config:
        orm_mode = True


# ----------------- Fase 2 -----------------
class AlertaCreate(BaseModel):
    mensaje: str
    tipo: str
    latitud: float
    longitud: float


class AlertaOut(AlertaCreate):
    id: int
    fecha: datetime

    class Config:
        orm_mode = True
# -----------------/Fase 2-----------------
