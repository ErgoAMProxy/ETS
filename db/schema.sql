-- ETS — Equipment Tracking System
-- PostgreSQL 15+

BEGIN;

-- Справочники

CREATE TABLE equipment_statuses (
    id          SMALLINT PRIMARY KEY,
    code        VARCHAR(30)  NOT NULL UNIQUE,
    title       VARCHAR(100) NOT NULL
);

INSERT INTO equipment_statuses (id, code, title) VALUES
    (1, 'IN_STOCK',    'В наличии'),
    (2, 'ISSUED',      'Выдано'),
    (3, 'IN_REPAIR',   'На ремонте'),
    (4, 'DECOMMISSIONED', 'Списано');

CREATE TABLE equipment_conditions (
    id          SMALLINT PRIMARY KEY,
    code        VARCHAR(30)  NOT NULL UNIQUE,
    title       VARCHAR(100) NOT NULL
);

INSERT INTO equipment_conditions (id, code, title) VALUES
    (1, 'NEW',        'Новое'),
    (2, 'GOOD',       'Рабочее'),
    (3, 'FAIR',       'С незначительными дефектами'),
    (4, 'DEFECTIVE',  'Неисправное');

-- Сотрудники

CREATE TABLE employees (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name   VARCHAR(200) NOT NULL CHECK (length(trim(full_name)) > 0),
    email       VARCHAR(200) NOT NULL UNIQUE CHECK (position('@' in email) > 1),
    position    VARCHAR(150),
    department  VARCHAR(150),
    is_active   BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now()
);

-- Оборудование

CREATE TABLE equipment (
    id                    BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    inventory_number      VARCHAR(50)  NOT NULL UNIQUE CHECK (length(trim(inventory_number)) > 0),
    name                  VARCHAR(200) NOT NULL CHECK (length(trim(name)) > 0),
    category              VARCHAR(100),
    purchase_date         DATE,
    current_status_id     SMALLINT     NOT NULL REFERENCES equipment_statuses(id),
    current_condition_id  SMALLINT     NOT NULL REFERENCES equipment_conditions(id),
    created_at            TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at            TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE INDEX idx_equipment_status    ON equipment(current_status_id);
CREATE INDEX idx_equipment_condition ON equipment(current_condition_id);
CREATE INDEX idx_equipment_name      ON equipment(lower(name));

-- Выдачи и возвраты

CREATE TABLE equipment_loans (
    id                      BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    equipment_id            BIGINT       NOT NULL REFERENCES equipment(id) ON DELETE RESTRICT,
    employee_id             BIGINT       NOT NULL REFERENCES employees(id) ON DELETE RESTRICT,
    issued_at               TIMESTAMPTZ  NOT NULL DEFAULT now(),
    due_at                  TIMESTAMPTZ,
    returned_at             TIMESTAMPTZ,
    condition_on_issue_id   SMALLINT     NOT NULL REFERENCES equipment_conditions(id),
    condition_on_return_id  SMALLINT     REFERENCES equipment_conditions(id),
    issued_by               VARCHAR(200),
    comment                 TEXT,
    CONSTRAINT chk_loan_due_after_issue
        CHECK (due_at IS NULL OR due_at > issued_at),
    CONSTRAINT chk_loan_return_after_issue
        CHECK (returned_at IS NULL OR returned_at >= issued_at),
    CONSTRAINT chk_loan_return_has_condition
        CHECK (returned_at IS NULL OR condition_on_return_id IS NOT NULL),
    CONSTRAINT chk_loan_return_not_without_date
        CHECK (returned_at IS NOT NULL OR condition_on_return_id IS NULL)
);

-- У одного оборудования не может быть двух активных выдач
CREATE UNIQUE INDEX uq_equipment_active_loan
    ON equipment_loans(equipment_id)
    WHERE returned_at IS NULL;

CREATE INDEX idx_loans_employee   ON equipment_loans(employee_id);
CREATE INDEX idx_loans_equipment  ON equipment_loans(equipment_id);
CREATE INDEX idx_loans_returned_at ON equipment_loans(returned_at);

-- История операций (append-only)

CREATE TABLE equipment_history (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    equipment_id  BIGINT       NOT NULL REFERENCES equipment(id) ON DELETE RESTRICT,
    employee_id   BIGINT       REFERENCES employees(id) ON DELETE SET NULL,
    operation     VARCHAR(30)  NOT NULL
                  CHECK (operation IN ('CREATE','UPDATE','ISSUE','RETURN',
                                       'STATUS_CHANGE','CONDITION_CHANGE',
                                       'REPAIR','DECOMMISSION')),
    condition_id  SMALLINT     REFERENCES equipment_conditions(id),
    comment       TEXT,
    performed_at  TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE INDEX idx_history_equipment ON equipment_history(equipment_id, performed_at DESC);
CREATE INDEX idx_history_employee  ON equipment_history(employee_id);
CREATE INDEX idx_history_operation ON equipment_history(operation);

-- Триггер: обновление updated_at у equipment

CREATE OR REPLACE FUNCTION trg_set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_equipment_updated_at
    BEFORE UPDATE ON equipment
    FOR EACH ROW EXECUTE FUNCTION trg_set_updated_at();

COMMIT;