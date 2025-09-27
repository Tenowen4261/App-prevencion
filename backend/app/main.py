# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from . import routes, models, database
from .socket_manager import socket_app

# ----------------- Inicialización -----------------
# Crear tablas automáticamente si no existen
models.Base.metadata.create_all(bind=database.engine)

# Inicializar la aplicación FastAPI
app = FastAPI(
    title="API Prevención de Riesgos",
    version="0.1.0",
    description="Backend para el sistema de reportes, alertas y prevención de riesgos."
)

# ----------------- CORS -----------------
# Definir orígenes permitidos (Frontend corre en 8080)
origins = [
    "http://localhost:8080",   # Vue frontend
    "http://127.0.0.1:8080"    # Alternativa (por si Vue usa 127.0.0.1)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080", "http://127.0.0.1:8080"],       # Permitir esos dominios
    allow_credentials=True,
    allow_methods=["*"],         # Todos los métodos (GET, POST, PUT, DELETE...)
    allow_headers=["*"],         # Todos los headers (incluye Authorization)
)

# ----------------- Rutas HTTP -----------------
# Incluir las rutas definidas en routes.py
app.include_router(routes.router)

# ----------------- Archivos estáticos -----------------
# Servir archivos subidos (ej: fotos de reportes)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# ----------------- WebSockets -----------------
# Montar socket.io para chat en tiempo real
app.mount("/socket.io", socket_app)

# ----------------- Root -----------------
@app.get("/")
def root():
    return {"mensaje": "✅ API de prevención de riesgos activa y funcionando"}
