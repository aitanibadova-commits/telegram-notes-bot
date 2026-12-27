FROM python:3.15-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY bot ./bot

ENV DB_PATH=/data/notes.db
VOLUME /data

CMD ["python", "-m", "bot.main"]
