# Database

СУБД: PostgreSQL 15+.

## Файлы
- `schema.sql` — DDL: таблицы, индексы, ограничения, триггер, справочники.
- `seed.sql` — тестовые данные.

## Применение
```bash
psql -h localhost -U ets_user -d ets -f db/schema.sql
psql -h localhost -U ets_user -d ets -f db/seed.sql