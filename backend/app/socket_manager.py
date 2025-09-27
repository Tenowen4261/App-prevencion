import socketio
from sqlalchemy.orm import Session
from .database import SessionLocal
from .models import Alerta
import asyncio
from datetime import datetime

sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins=[])
socket_app = socketio.ASGIApp(sio)

@sio.event
async def connect(sid, environ):
    print(f"✅ Cliente conectado: {sid}")
    await sio.emit("conectado", {"mensaje": "✅ Conectado al servidor WebSocket"}, to=sid)

@sio.event
async def disconnect(sid):
    print(f"❌ Cliente desconectado: {sid}")

@sio.event
async def enviar_alerta(sid, data):
    print(f"🚨 Alerta recibida de {sid}: {data}")

    # Guardar alerta en base de datos (sin bloquear el event loop)
    def db_guardar_alerta():
        db: Session = SessionLocal()
        try:
            alerta = Alerta(
                mensaje=data.get("mensaje", ""),
                tipo=data.get("tipo", ""),
                latitud=data.get("latitud", 0),
                longitud=data.get("longitud", 0),
                fecha=datetime.utcnow()
            )
            db.add(alerta)
            db.commit()
            db.refresh(alerta)
            return alerta
        finally:
            db.close()

    alerta_guardada = await asyncio.get_event_loop().run_in_executor(None, db_guardar_alerta)

    # Emitir alerta con datos persistidos
    await sio.emit("alerta", {
        "id": alerta_guardada.id,
        "mensaje": alerta_guardada.mensaje,
        "tipo": alerta_guardada.tipo,
        "latitud": alerta_guardada.latitud,
        "longitud": alerta_guardada.longitud,
        "fecha": alerta_guardada.fecha.isoformat()
    })
