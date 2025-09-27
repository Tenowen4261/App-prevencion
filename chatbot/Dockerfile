FROM rasa/rasa:3.5.10-full

# Establece el directorio de trabajo
WORKDIR /app

# Copia todos los archivos de entrenamiento
COPY . /app

# *** CRÍTICO: Redireccionamiento y Limpieza del Caché ***

# 1. Redirige RASA_HOME a /tmp, garantizando que el caché de SQLite se escriba en un lugar con permisos.
ENV RASA_HOME=/tmp/.rasa

# 2. Deshabilita el caché interno de Rasa (complementario).
ENV RASA_NO_CACHE=true

# 3. Temporalmente usa el usuario root para la limpieza forzada de caché y configuración de permisos de salida.
USER root

# 4. Limpia explícitamente cualquier caché residual en el directorio de trabajo actual.
RUN rm -rf .rasa

# 5. Limpia el directorio de RASA_HOME que acabamos de definir.
RUN rm -rf ${RASA_HOME}

# 6. Crea el directorio de salida 'models' y asegura que el usuario 1000 pueda escribir en él.
RUN mkdir -p models/ && chown -R 1000:0 models/

# 7. Vuelve al usuario no-root (UID 1000) para ejecutar el entrenamiento de Rasa.
USER 1000

# Entrena el modelo.
RUN rasa train --out models/ --force

# Expone el puerto de la API de Rasa
EXPOSE 5005

# Comando de inicio CORREGIDO: Inicia el servidor Rasa. 
# La imagen base ya tiene 'rasa' como ENTRYPOINT, por lo que solo necesitamos el comando 'run'.
CMD ["run", "--enable-api", "--cors", "*", "-m", "models/"]
