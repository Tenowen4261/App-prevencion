# Usando una imagen base de Python 3.10
FROM python:3.10-slim

# Instalar dependencias del sistema necesarias (incluye bcrypt build deps)
RUN apt-get update && apt-get install -y libpq-dev gcc python3-dev musl-dev netcat-openbsd



# Instalar las dependencias del sistema necesarias para psycopg2
RUN apt-get update && apt-get install -y libpq-dev

# Establecer el directorio de trabajo
WORKDIR /app

# Copiar el archivo de requerimientos
COPY requirements.txt .

# Instalar las dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Instalar spaCy y descargar el modelo necesario
RUN pip install spacy
RUN python -m spacy download es_core_news_sm

# Copiar el código de la aplicación
COPY ./app ./app

# Comando para ejecutar la aplicación con Uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
