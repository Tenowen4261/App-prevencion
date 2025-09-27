FROM python:3.10-slim

WORKDIR /ai_module

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Instalar modelo spaCy español
RUN python -m spacy download es_core_news_sm

COPY ./models ./models
COPY ./data ./data

CMD ["python", "models/train_model.py"]
