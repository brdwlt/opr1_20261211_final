
FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DB_PATH=/app/data/shorturl.db
ENV BASE_URL=http://localhost:8001

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY shorturl_app.py .

RUN mkdir -p /app/data

VOLUME ["/app/data"]

EXPOSE 80

CMD ["uvicorn", "shorturl_app:app", "--host", "0.0.0.0", "--port", "80"]

