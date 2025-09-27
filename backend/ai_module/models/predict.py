import os
import sys
import numpy as np
import spacy
from joblib import load

# Paths
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(ROOT_DIR, "model.joblib")

def load_model():
    """Carga el modelo entrenado con etiquetas y carga spaCy desde es_core_news_sm"""
    import pathlib
    pathlib.PosixPath = pathlib.WindowsPath  # Fix para Windows

    print(f"[INFO] Cargando modelo desde: {MODEL_PATH}")
    data = load(MODEL_PATH)
    print("[INFO] Modelo cargado correctamente")

    model = data["model"]
    labels = data["labels"]

    # 🔹 Cargar siempre el modelo de spaCy desde local
    try:
        nlp = spacy.load("es_core_news_sm")
        print("[INFO] spaCy cargado correctamente (es_core_news_sm)")
    except OSError:
        print("[ERROR] No se encontró el modelo de spaCy. Instálalo con:")
        print("        python -m spacy download es_core_news_sm")
        sys.exit(1)

    return model, labels, nlp

def preprocess_text(nlp, texts):
    """Extrae vectores promedio spaCy de una lista de textos"""
    print("[INFO] Procesando texto con spaCy...")
    vectors = []
    for i, doc in enumerate(nlp.pipe(texts, disable=["parser", "ner", "tagger"])):
        print(f"[DEBUG] Doc {i} vector shape: {doc.vector.shape}, norm={np.linalg.norm(doc.vector):.4f}")
        vectors.append(doc.vector)
    return np.array(vectors)

def predict_tipo_riesgo(model, labels, nlp, descripcion, latitud, longitud):
    """Recibe texto y coords, retorna etiqueta y probabilidad"""
    text_vector = preprocess_text(nlp, [descripcion])
    coords = np.array([[latitud, longitud]])
    X = np.hstack([text_vector, coords])
    print(f"[DEBUG] Shape de features: {X.shape}")

    pred_code = model.predict(X)[0]
    pred_label = labels[pred_code]

    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(X)[0][pred_code]
        return pred_label, proba
    else:
        return pred_label, None

def main():
    if len(sys.argv) != 4:
        print("Uso: python predict.py 'descripcion' latitud longitud")
        sys.exit(1)

    descripcion = sys.argv[1]
    latitud = float(sys.argv[2])
    longitud = float(sys.argv[3])

    print(f"[INFO] Texto recibido: {descripcion}")
    print(f"[INFO] Coordenadas: lat={latitud}, lon={longitud}")

    model, labels, nlp = load_model()
    pred, proba = predict_tipo_riesgo(model, labels, nlp, descripcion, latitud, longitud)

    print("========== RESULTADO ==========")
    print(f"Predicción tipo de riesgo: {pred}")
    if proba is not None:
        print(f"Confianza del modelo: {proba:.4f}")

if __name__ == "__main__":
    main()
