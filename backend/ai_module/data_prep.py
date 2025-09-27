# /ai_module/data_prep.py
"""
Script simple de preparación/limpieza de datos para el módulo de IA.
Lee:  ai_module/data/sample_data.csv
Escribe: ai_module/data/cleaned_data.csv

Objetivos:
- Normalizar columnas básicas (fechas, lat/lon).
- Eliminar duplicados y filas sin ubicación válida.
- Imputación simple para campos faltantes.
- Exportar CSV listo para entrenamiento.
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT_DIR, "data")
INPUT_CSV = os.path.join(DATA_DIR, "sample_data.csv")
OUTPUT_CSV = os.path.join(DATA_DIR, "cleaned_data.csv")

def load_data(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Archivo no encontrado: {path}")
    return pd.read_csv(path)

def parse_datetime(col):
    # intenta parsear fechas comunes; si falla, devuelve NaT
    return pd.to_datetime(col, errors="coerce", utc=False)

def clean_coordinates(df, lat_col="latitude", lon_col="longitude"):
    # Normaliza nombres de columnas comunes
    if lat_col not in df.columns or lon_col not in df.columns:
        # intenta detectar columnas similares
        possible_lat = [c for c in df.columns if "lat" in c.lower()]
        possible_lon = [c for c in df.columns if "lon" in c.lower() or "lng" in c.lower()]
        if possible_lat:
            lat_col = possible_lat[0]
        if possible_lon:
            lon_col = possible_lon[0]

    df[lat_col] = pd.to_numeric(df[lat_col], errors="coerce")
    df[lon_col] = pd.to_numeric(df[lon_col], errors="coerce")

    # Filtrar coordenadas fuera de rango (colombia approx. lat: -5 a 13, lon: -82 a -67)
    df = df[df[lat_col].between(-5, 13, inclusive="both")]
    df = df[df[lon_col].between(-82, -67, inclusive="both")]
    return df, lat_col, lon_col

def basic_imputation(df, text_cols=None):
    if text_cols is None:
        text_cols = [c for c in df.columns if df[c].dtype == object]
    for c in text_cols:
        df[c] = df[c].fillna("").astype(str).str.strip()
    # rellenar valores numéricos con mediana
    num_cols = df.select_dtypes(include=[np.number]).columns
    for c in num_cols:
        df[c] = df[c].fillna(df[c].median())
    return df

def feature_engineering(df, timestamp_col="created_at"):
    # parsear fecha/hora y crear features temporales simples
    if timestamp_col in df.columns:
        df[timestamp_col] = parse_datetime(df[timestamp_col])
        df["year"] = df[timestamp_col].dt.year
        df["month"] = df[timestamp_col].dt.month
        df["day"] = df[timestamp_col].dt.day
        df["hour"] = df[timestamp_col].dt.hour
    return df

def main():
    print("Cargando datos desde:", INPUT_CSV)
    df = load_data(INPUT_CSV)

    # eliminar duplicados exactos
    before = len(df)
    df = df.drop_duplicates()
    print(f"Filas antes: {before}, después dedup: {len(df)}")

    # limpiar coordenadas (asume columnas 'latitude' y 'longitude' o similares)
    df, lat_col, lon_col = clean_coordinates(df, lat_col="latitude", lon_col="longitude")
    print(f"Usando columnas de coordenadas: {lat_col}, {lon_col} | Filas restantes: {len(df)}")

    # imputación básica para texto y numéricos
    df = basic_imputation(df)

    # features temporales si existe columna 'created_at' o 'timestamp'
    if "created_at" in df.columns:
        ts_col = "created_at"
    elif "timestamp" in df.columns:
        ts_col = "timestamp"
    else:
        ts_col = None

    if ts_col:
        df = feature_engineering(df, timestamp_col=ts_col)
        print(f"Feature engineering aplicado sobre: {ts_col}")
    else:
        print("No se detectó columna de timestamp (created_at o timestamp).")

    # opcional: convertir categorías pequeñas a índices (ejemplo)
    if "category" in df.columns:
        df["category"] = df["category"].astype(str).str.lower().str.replace(r"\s+", "_", regex=True)
        df["category_idx"] = pd.factorize(df["category"])[0]

    # guardar CSV limpio
    os.makedirs(DATA_DIR, exist_ok=True)
    df.to_csv(OUTPUT_CSV, index=False)
    print("Dataset limpio guardado en:", OUTPUT_CSV)
    print("Columnas finales:", df.columns.tolist())
    print("Filas finales:", len(df))

if __name__ == "__main__":
    main()
