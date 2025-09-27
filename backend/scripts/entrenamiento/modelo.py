import spacy
from backend.scripts.entrenamiento.dataset import obtener_dataset
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from ai_module.models import train_model
import joblib

nlp = spacy.load("es_core_news_sm")  # Modelo en español

# Convertir texto en vectores
def texto_a_vector(texto):
    return nlp(texto).vector

df = obtener_dataset()
df = df.dropna()

# Vectorizar descripciones
X = df["descripcion"].apply(texto_a_vector).tolist()
y = df["tipo"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

clf = RandomForestClassifier()
clf.fit(X_train, y_train)

joblib.dump(clf, "modelo_riesgo.pkl")

print("Entrenando modelo y guardando archivos...")
train_model  # Al importar, se ejecuta el entrenamiento
print("Entrenamiento completado.")
