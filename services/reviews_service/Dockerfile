FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y build-essential libpq-dev && rm -rf /var/lib/apt/lists/*

COPY . /app

RUN pip install --no-cache-dir -r requirements.txt

ENV DB_HOST=db
ENV DB_PORT=5433
ENV DB_USER=postgres
ENV DB_PASSWORD=postgres
ENV DB_NAME=smartmeetingroom

EXPOSE 8004

CMD ["uvicorn", "services.reviews_service.app.main:app", "--host", "0.0.0.0", "--port", "8004"]
