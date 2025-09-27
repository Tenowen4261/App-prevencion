import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from joblib import load
import numpy as np
import spacy

router = APIRouter()

# Cargar modelo y spaCy al iniciar el módulo (mejor si el backend está siempre levantado)
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(ROOT_DIR, "..", "models", "model.joblib")

try:
    model_data = load(MODEL_PATH)
    clf = model_data["model"]
    labels = model_data["labels"]
    nlp = spacy.load("es_core_news_sm")
except Exception as e:
    print(f"Error cargando modelo: {e}")
    clf = None
    labels = None
    nlp = None


class PredictRequest(BaseModel):
    descripcion: str = Field(..., example="Robo en zona céntrica")
    latitud: float = Field(..., example=4.6097)
    longitud: float = Field(..., example=-74.0817)


class PredictResponse(BaseModel):
    tipo_riesgo: str


@router.post("/predict", response_model=PredictResponse)
def predict_risk(data: PredictRequest):
    if not clf or not nlp or not labels:
        raise HTTPException(status_code=500, detail="Modelo no disponible")

    # Procesar texto y coordenadas para crear vector de entrada
    doc_vector = nlp(data.descripcion).vector.reshape(1, -1)
    coords = np.array([[data.latitud, data.longitud]])
    X = np.hstack([doc_vector, coords])

    # Predecir
    y_pred = clf.predict(X)[0]
    riesgo = labels.get(y_pred, "Desconocido")

    return PredictResponse(tipo_riesgo=riesgo)
