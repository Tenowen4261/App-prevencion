import os
import pandas as pd
import numpy as np
import folium
from sklearn.cluster import DBSCAN
from joblib import dump
from sqlalchemy import create_engine
from geopy.distance import geodesic

# Paths
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
# Ya no necesitamos los directorios para el CSV
# DATA_DIR = os.path.join(ROOT_DIR, "..", "data")
# INPUT_CSV = os.path.join(DATA_DIR, "cleaned_data.csv")
MODEL_PATH = os.path.join(ROOT_DIR, "model.joblib")
MAP_OUTPUT_HTML = os.path.join(ROOT_DIR, "clusters_map.html")


def load_data_from_db():
    """
    Se conecta a la base de datos, carga los datos de los reportes y
    los devuelve como un DataFrame de Pandas.
    """
    try:
        # **Asegúrate de que esta URL de conexión coincida con tu base de datos real**
        # Ejemplo para PostgreSQL. Reemplaza los corchetes con tus credenciales.
        # Por ejemplo: 'postgresql://miusuario:micontraseña@localhost:5432/mibd'
        DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/reportesdb"
        
        engine = create_engine(DATABASE_URL)
        # La consulta solo selecciona las columnas necesarias para el clustering
        query = "SELECT latitud, longitud FROM reportes"
        df = pd.read_sql(query, engine)
        
        print(f"✅ Se cargaron {len(df)} reportes de la base de datos.")
        
        # Opcional: imprimir los primeros 5 reportes para verificación
        print("Primeros 5 reportes cargados:\n", df.head())
        
        return df
    except Exception as e:
        print(f"❌ Error al conectar o cargar datos de la base de datos: {e}")
        return None

def plot_clusters(df, clusters, output_path):
    print("Generando mapa de clusters para visualización...")
    if not df.empty:
        start_coords = (df['latitud'].mean(), df['longitud'].mean())
    else:
        start_coords = (4.711, -74.072)
    m = folium.Map(location=start_coords, zoom_start=12)
    colors = ['red', 'blue', 'green', 'purple', 'orange', 'darkred', 'lightred', 'beige', 'darkblue', 'darkgreen', 'cadetblue', 'darkpurple', 'white', 'pink', 'lightblue', 'lightgreen', 'gray', 'black', 'lightgray']
    
    cluster_points = []
    for cluster_id in np.unique(clusters):
        if cluster_id == -1:
            continue
        cluster_df = df[clusters == cluster_id]
        if len(cluster_df) < 2:
            continue
            
        center_lat = cluster_df['latitud'].median()
        center_lon = cluster_df['longitud'].median()
        cluster_center = (center_lat, center_lon)
        
        max_distance_meters = 0
        for _, row in cluster_df.iterrows():
            point = (row['latitud'], row['longitud'])
            distance_meters = geodesic(cluster_center, point).meters
            if distance_meters > max_distance_meters:
                max_distance_meters = distance_meters

        radius_factor = 2.0
        scaled_radius = max_distance_meters * radius_factor
        color = colors[cluster_id % len(colors)]
        
        folium.Circle(
            location=cluster_center,
            radius=scaled_radius,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.3
        ).add_to(m)

        # Esta es la parte crucial: aquí se añade la propiedad 'radius'
        cluster_points.append({
            'cluster_id': int(cluster_id),
            'latitud': center_lat,
            'longitud': center_lon,
            'size': int(len(cluster_df)),
            'radius': scaled_radius
        })

    m.save(output_path)
    print(f"Mapa guardado en: {output_path}")
    return cluster_points

def main():
    print("Iniciando entrenamiento del modelo de análisis de riesgo geoespacial...")
    
    # Cargar datos desde la base de datos en lugar del CSV
    df = load_data_from_db()
    
    # Si no se pudo conectar o no hay suficientes datos, salir
    if df is None or len(df) < 2:
        print("No hay suficientes datos para realizar el clustering. Se necesitan al menos 2 puntos.")
        return
    
    # Aseguramos que las columnas de latitud y longitud sean numéricas
    df['latitud'] = pd.to_numeric(df['latitud'], errors='coerce')
    df['longitud'] = pd.to_numeric(df['longitud'], errors='coerce')
    df.dropna(subset=['latitud', 'longitud'], inplace=True)
    
    # Usar solo las coordenadas para el clustering
    coords = df[['latitud', 'longitud']].values
    
    print("Realizando clustering DBSCAN para encontrar zonas de riesgo...")
    # EPS: Radio de búsqueda en grados decimales (aprox. 0.001 -> 111m)
    # min_samples: Mínimo de reportes para formar un cluster
    dbscan = DBSCAN(eps=0.015, min_samples=3).fit(coords)
    clusters = dbscan.labels_
    
    # Identificar y contar los clusters encontrados
    n_clusters = len(set(clusters)) - (1 if -1 in clusters else 0)
    n_noise = list(clusters).count(-1)
    
    print(f"Clusters encontrados: {n_clusters}")
    print(f"Puntos de ruido (outliers): {n_noise}")

    # Guardar los clusters encontrados
    df['cluster_id'] = clusters
    
    # Generar visualización del mapa para validación
    hotspot_data = plot_clusters(df, clusters, MAP_OUTPUT_HTML)

    # Guardar el modelo y los datos de los hotspots
    dump({
        'clusterer': dbscan,
        'hotspots': hotspot_data,
        'data': df
    }, MODEL_PATH)

    print("Modelo de clustering y datos de hotspots guardados en:", MODEL_PATH)

if __name__ == "__main__":
    main()