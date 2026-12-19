# Database Design — ETS

## ER-диаграмма

```mermaid
erDiagram
    EMPLOYEES ||--o{ EQUIPMENT_LOANS : "получает"
    EQUIPMENT ||--o{ EQUIPMENT_LOANS : "выдаётся"
    EQUIPMENT ||--o{ EQUIPMENT_HISTORY : "имеет историю"
    EMPLOYEES ||--o{ EQUIPMENT_HISTORY : "совершает операции"
    EQUIPMENT_CONDITIONS ||--o{ EQUIPMENT_LOANS : "состояние при выдаче"
    EQUIPMENT_CONDITIONS ||--o{ EQUIPMENT_LOANS : "состояние при возврате"
    EQUIPMENT_CONDITIONS ||--o{ EQUIPMENT : "текущее состояние"
    EQUIPMENT_STATUSES ||--o{ EQUIPMENT : "текущий статус"

    EMPLOYEES {
        bigint id PK
        varchar full_name
        varchar email UK
        varchar position
        varchar department
        boolean is_active
        timestamptz created_at
    }

    EQUIPMENT {
        bigint id PK
        varchar inventory_number UK
        varchar name
        varchar category
        date purchase_date
        bigint current_status_id FK
        bigint current_condition_id FK
        timestamptz created_at
        timestamptz updated_at
    }

    EQUIPMENT_LOANS {
        bigint id PK
        bigint equipment_id FK
        bigint employee_id FK
        timestamptz issued_at
        timestamptz due_at
        timestamptz returned_at
        bigint condition_on_issue_id FK
        bigint condition_on_return_id FK
        varchar issued_by
        varchar comment
    }

    EQUIPMENT_HISTORY {
        bigint id PK
        bigint equipment_id FK
        bigint employee_id FK
        varchar operation
        bigint condition_id FK
        varchar comment
        timestamptz performed_at
    }

    EQUIPMENT_STATUSES {
        smallint id PK
        varchar code UK
        varchar title
    }

    EQUIPMENT_CONDITIONS {
        smallint id PK
        varchar code UK
        varchar title
    }
```
# 1. Установить PostgreSQL 15+ и запустить сервер
# 2. Создать БД и пользователя
sudo -u postgres psql -c "CREATE USER ets_user WITH PASSWORD 'ets_pass';"
sudo -u postgres psql -c "CREATE DATABASE ets OWNER ets_user;"

# 3. Применить схему и тестовые данные
psql -h localhost -U ets_user -d ets -f schema.sql
psql -h localhost -U ets_user -d ets -f seed.sql

# 4. Проверить подключение
psql -h localhost -U ets_user -d ets -c "\dt"