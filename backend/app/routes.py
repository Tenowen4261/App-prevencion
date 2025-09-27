# backend/app/routes.py
from fastapi import APIRouter, Depends, HTTPException, Form, File, UploadFile, status
from sqlalchemy.orm import Session
from typing import List, Optional
from . import models, database, schemas
import joblib
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import shutil
import os

from .socket_manager import sio
from .database import SessionLocal
from .models import (
    Reporte as ReporteModel,
    Usuario as UsuarioModel,
    Alerta,
    AlertaCreate,
    AlertaOut
)
from . import security
from .schemas import UsuarioCreate, UsuarioOut, Token, TokenData
from pydantic import BaseModel

router = APIRouter()

# ────────────────────────────────
# Dependencia para sesión de base de datos
# ────────────────────────────────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --------------------------
# Autenticación y registros
# --------------------------
@router.post("/auth/register", response_model=UsuarioOut, status_code=status.HTTP_201_CREATED)
def register(usuario: UsuarioCreate, db: Session = Depends(get_db)):
    existente = db.query(UsuarioModel).filter(UsuarioModel.correo == usuario.correo).first()
    if existente:
        raise HTTPException(status_code=400, detail="El correo ya está registrado")

    hashed_pw = security.get_password_hash(usuario.contraseña)
    nuevo = UsuarioModel(
        nombre=usuario.nombre,
        correo=usuario.correo,
        contraseña=hashed_pw,
        rol="usuario"  # registro público => rol usuario
    )
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo


class LoginRequest(BaseModel):
    correo: str
    contrasena: str

@router.post("/login", response_model=Token)
def login(datos: LoginRequest, db: Session = Depends(get_db)):
    usuario = db.query(UsuarioModel).filter(UsuarioModel.correo == datos.correo).first()
    if not usuario or not security.verify_password(datos.contrasena, usuario.contraseña):  # 👈 corregido
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas")

    # Crear token
    access_token_expires = timedelta(minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")))
    token_payload = {"sub": str(usuario.id), "role": usuario.rol, "email": usuario.correo}
    token = security.create_access_token(token_payload, expires_delta=access_token_expires)

    # 👇 Aquí agregamos user_id al response sin eliminar nada
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": usuario.rol,
        "user_id": usuario.id
    }


@router.get("/users/me", response_model=UsuarioOut)
def read_users_me(current_user: UsuarioModel = Depends(security.get_current_user)):
    return current_user


# --------------------------
# Aquí un endpoint para administración simple (ejemplo)
# --------------------------
@router.get("/admin", dependencies=[Depends(security.require_role("admin"))])
def admin_only():
    return {"mensaje": "Acceso admin OK"}


@router.get("/moderador", dependencies=[Depends(security.require_role("admin", "moderador"))])
def moderador_ok():
    return {"mensaje": "Acceso moderador OK"}


# ────────────────────────────────
# Pydantic para Reportes (salida)
# ────────────────────────────────
class ReporteOut(BaseModel):
    id: int
    usuario_id: int
    fecha: datetime
    latitud: float
    longitud: float
    tipo: str
    descripcion: str
    foto: Optional[str] = None

    class Config:
        orm_mode = True

# ────────────────────────────────
# Endpoints: Reportes (crear requiere autenticación)
# ────────────────────────────────
@router.post("/reportes/", response_model=ReporteOut)
async def crear_reporte_con_foto(
    usuario_id: int = Form(...),
    tipo: str = Form(...),
    descripcion: str = Form(...),
    latitud: float = Form(...),
    longitud: float = Form(...),
    foto: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: UsuarioModel = Depends(security.get_current_user)  # 👈 autenticación obligatoria
):
    # 👇 Validación extra: solo el propio usuario o admin
    if current_user.id != usuario_id and current_user.rol != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No puedes crear reportes para otro usuario")

    # Verificar que el usuario exista
    usuario = db.query(UsuarioModel).filter(UsuarioModel.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=400, detail=f"El usuario con id={usuario_id} no existe")

    # Crear directorio uploads si no existe
    upload_dir = "uploads"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)

    foto_url = None
    if foto:
        safe_name = f"{int(datetime.utcnow().timestamp())}_{foto.filename}"
        file_path = os.path.join(upload_dir, safe_name)
        try:
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(foto.file, buffer)
            foto_url = f"/uploads/{safe_name}"
        finally:
            try:
                foto.file.close()
            except Exception:
                pass

    nuevo_reporte = ReporteModel(
        usuario_id=usuario_id,
        fecha=datetime.utcnow(),
        tipo=tipo,
        descripcion=descripcion,
        latitud=latitud,
        longitud=longitud,
        foto=foto_url
    )

    try:
        db.add(nuevo_reporte)
        db.commit()
        db.refresh(nuevo_reporte)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error guardando reporte: {str(e)}")

    # Emitir alerta vía socket (no bloqueante)
    try:
        await sio.emit("alerta", {
            "id": nuevo_reporte.id,
            "tipo": nuevo_reporte.tipo,
            "latitud": nuevo_reporte.latitud,
            "longitud": nuevo_reporte.longitud,
            "descripcion": nuevo_reporte.descripcion,
            "fecha": nuevo_reporte.fecha.isoformat() if nuevo_reporte.fecha else None,
            "foto_url": nuevo_reporte.foto
        })
    except Exception:
        pass

    return nuevo_reporte

@router.get("/reportes/", response_model=List[ReporteOut])
def obtener_reportes(db: Session = Depends(get_db)):
    return db.query(ReporteModel).all()


# ────────────────────────────────
# Endpoints: Usuarios (obtener usuarios reservado a admin)
# ────────────────────────────────
@router.get("/usuarios", response_model=List[UsuarioOut], dependencies=[Depends(security.require_role("admin"))])
def obtener_usuarios(db: Session = Depends(get_db)):
    return db.query(UsuarioModel).all()


# ────────────────────────────────
# Fase 2: Alertas
# ────────────────────────────────
@router.post("/emitir-alerta", response_model=AlertaOut, dependencies=[Depends(security.require_role("admin", "moderador"))])
def emitir_alerta(alerta: AlertaCreate, db: Session = Depends(get_db)):
    nueva_alerta = Alerta(**alerta.dict())
    db.add(nueva_alerta)
    db.commit()
    db.refresh(nueva_alerta)

    import asyncio
    asyncio.create_task(sio.emit("alerta", {
        "mensaje": nueva_alerta.mensaje,
        "tipo": nueva_alerta.tipo,
        "latitud": nueva_alerta.latitud,
        "longitud": nueva_alerta.longitud,
        "fecha": nueva_alerta.fecha.isoformat()
    }))

    return nueva_alerta

@router.get("/alertas", response_model=List[AlertaOut])
def listar_alertas(db: Session = Depends(get_db)):
    return db.query(Alerta).order_by(Alerta.fecha.desc()).all()


# ────────────────────────────────
# Hotspots (mantengo tu endpoint)
# ────────────────────────────────
class HotspotOut(BaseModel):
    cluster_id: int
    latitud: Optional[float] = None
    longitud: Optional[float] = None
    size: int

@router.get("/hotspots/", response_model=List[HotspotOut])
def get_hotspots():
    MODEL_PATH = Path("/app/ai_module/models/model.joblib")

    try:
        if not MODEL_PATH.exists():
            raise HTTPException(
                status_code=503,
                detail="Datos de hotspots no disponibles. El archivo del modelo no existe."
            )

        modelo_cargado = joblib.load(MODEL_PATH)
        hotspots_data = modelo_cargado.get("hotspots", [])
        if not hotspots_data:
            raise HTTPException(
                status_code=503,
                detail="Datos de hotspots no disponibles. Entrena el modelo para generar hotspots."
            )
        return hotspots_data

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado al cargar el modelo de hotspots: {e}"
        )
