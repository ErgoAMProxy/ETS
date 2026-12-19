# Проверка базы данных ETS

Дата проверки: 2026-12-19
СУБД: PostgreSQL 19 (локально, Windows)
Кодировка БД: UTF8

## 1. Создание таблиц

Команда:
```bash
psql -h localhost -U ets_user -d ets -f db/schema.sql