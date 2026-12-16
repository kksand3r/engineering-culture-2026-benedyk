# Образ сервісу «Афіша подій»
FROM python:3.12-slim

WORKDIR /app

# Конфігурація передається через змінні оточення; вимикаємо байткод і буферизацію виводу
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Встановлюємо залежності окремим шаром до копіювання коду, щоб кешувати шар при змінах у src/
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Копіюємо лише код сервісу (без .env і службових каталогів)
COPY src/ ./src/

# Запускаємо процес від непривілейованого користувача
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

EXPOSE 8000
CMD ["python", "-m", "app"]
