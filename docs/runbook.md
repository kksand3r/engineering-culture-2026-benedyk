# Runbook: «Афіша подій»

## Призначення сервісу

Сервіс надає HTTP API для каталогу подій (`GET /items`, `POST /items`, `GET /items/{id}`, `DELETE /items/{id}`), перевірки стану (`GET /health`) та службового підсумку (`GET /summary`).

## Запуск і зупинка

Локальний запуск:

```bash
make run
```

Запуск контейнерного образу:

```bash
docker run --rm -p 8000:8000 --env-file .env ghcr.io/kksand3r/engineering-culture-2026-benedyk:v0.1.0
```

## Перевірка працездатності

```bash
curl -f http://127.0.0.1:8000/health
```

Очікувана відповідь: статус `200 OK` і тіло `{"status": "ok"}`.

## Де шукати логи та метрики

Сервіс виводить структуровані JSON-логи кожного запиту у стандартний потік виводу (`stdout` процесу `uvicorn` або `docker logs <container_id>`). Стандартний `access_log` Uvicorn вимкнено.

Кожен запис логу містить поля `ts` (UTC ISO-8601), `level` (`info` / `warning` / `error`), `event`, `request_id` (також повертається у заголовку `X-Request-ID`), `method`, `path`, `status`, `duration_ms`.

Агреговані метрики (`requests_total`, `errors_total`, `status_codes`, `duration_ms_p95`) доступні на ендпойнті `GET /metrics`. Для швидкої перевірки живості можна також запускати `python tools/healthcheck.py`.

## Типові збої та дії чергового

1. **`GET /summary` повертає `503 Service Unavailable`**: не задано змінну оточення `INTERNAL_API_KEY`. Перевірте `.env` або параметри запуску контейнера та перезапустіть процес.
2. **`GET /summary` повертає `401 Unauthorized`**: клієнт передав відсутній або невірний заголовок `X-Internal-Key`.
3. **Зависання або регресія після релізу**: виконайте відкат до попереднього стабільного тегу згідно з [інструкцією відкату](rollback.md).
4. **Очищення даних після рестарту**: поточна версія використовує `ItemStorage` у пам'яті процесу; після перезапуску список подій порожній за проєктом.

## Як відкотити

У разі деградації після нового релізу поверніться на попередній стабільний образ згідно з [docs/rollback.md](rollback.md):

```bash
docker run --rm -p 8000:8000 ghcr.io/kksand3r/engineering-culture-2026-benedyk:v0.1.0
```

## Аварія: масові відповіді 500

Якщо `GET /items` або інший ендпойнт починає віддавати HTTP `500`, виконайте перевірку метрик і логів:

```bash
curl -s http://127.0.0.1:8000/metrics
python3 tools/healthcheck.py http://127.0.0.1:8000
grep '"status": 500' incident.log | head -5
```

За класом винятку в полі `"error"` локалізуйте проблемний модуль (наприклад, `ZeroDivisionError` у `src/app/archive.py` після 90 секунд роботи). За потреби негайно поверніть стабільний образ `v0.1.0` згідно з розділом «Як відкотити» вище.
