# Рев'ю патча асистента (ЛР11)

## Знахідка 1. Вигаданий метод `csv.writer.write_row`

Що не так. У `src/app/reports.py:31` викликається `writer.write_row(_as_row(item))`, але в стандартному модулі `csv` існує лише `writerow` (без підкреслення), попри заспокійливий коментар над рядком.

Чим загрожує. Щойно в сервісі з'явиться хоча б один запис, будь-який виклик `build_csv` та `GET /reports/export.csv` завершується аварією `500 Internal Server Error` (`AttributeError`).

Як перевірено. Після створення події через `POST /items` запит `GET /reports/export.csv` падав з `AttributeError: '_csv.writer' object has no attribute 'write_row'`; новий тест `test_export_contains_every_item` у `tests/test_reports.py` відтворює це падіння на початковому модулі.

## Знахідка 2. Path traversal у параметрі `filename`

Що не так. У `src/app/reports.py:65` значення query-параметра `filename` без жодної перевірки передається в `os.path.join(EXPORT_DIR, filename)` і відкривається на запис.

Чим загрожує. Клієнт може передати `filename=../escape.csv` або абсолютний шлях і записати чи перезаписати довільний файл за межами каталогу `exports/` від імені користувача процесу.

Як перевірено. Запит `GET /reports/export.csv?filename=../escape.csv` створював файл поза `exports/`; після виправлення тест `test_export_rejects_path_traversal` перевіряє повернення `400` і відсутність файлу.

## Знахідка 3. Порожній тест, зелений за будь-якої реалізації

Що не так. У `tests/test_reports.py:18` тест `test_export_contains_every_item` викликає `storage.clear()` і не додає жодного запису, тож цикл `for item in storage.list_all():` виконується нуль разів.

Чим загрожує. Тіло циклу в `build_csv` ніколи не виконується під час `make test`, через що дефект `writer.write_row` залишився невидимим і пайплайн показав зелену галочку на зламаному коді.

Як перевірено. Початковий `pytest tests/test_reports.py` проходив успішно навіть із `writer.write_row`; після додавання двох записів у тест він одразу почав падати на початковій версії `src/app/reports.py`.

## Знахідка 4. Зайва складність через фабрику для одного формату

Що не так. У `src/app/reports.py:35` оголошено `ReportFormatter`, `CsvReportFormatter` і `ReportFormatterFactory`, які обслуговують єдиний формат `"csv"` і лише викликають `build_csv(items)`.

Чим загрожує. Зайві три класи роздувають модуль удвічі без жодної вигоди, ускладнюють читання та підтримку коду при кожній майбутній зміні експорту.

Як перевірено. Переглянув усі місця виклику у `src/app/reports.py`: фабрика використовувалася лише в одному рядку `export_csv`, тому заміна на прямий виклик `build_csv(storage.list_all())` спростила модуль без зміни поведінки.
