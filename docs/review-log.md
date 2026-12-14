# Журнал рев'ю

## ЛР3

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3
  Використано запасний PR курсу (робота за індивідуальним графіком, призначених відкритих PR одногрупників на момент виконання не було): знайдено критичну помилку зрізу `items[offset:limit]` замість `items[offset : offset + limit]`, відсутність валідації від'ємних `limit`/`offset` (HTTP 422) та занадто слабку перевірку `total >= 0` у тесті.
- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4
  Використано другий запасний PR курсу: знайдено відсутність HTTP 404 для неіснуючого `id` зі створенням фантомного запису в приватному `storage._items`, помилкове використання `ItemCreate` для часткового `PATCH` (затирає непередані поля) та обчислення `created=datetime.now(UTC)` один раз під час імпорту модуля.

Власний pull request рефакторингу (https://github.com/kksand3r/engineering-culture-2026-benedyk/pull/16): зовнішніх зауважень до моменту злиття не надійшло.
