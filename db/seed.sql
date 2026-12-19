BEGIN;

INSERT INTO employees (full_name, email, position, department) VALUES
    ('Иванов Иван Иванович', 'ivanov@example.com', 'Инженер', 'ИТ-отдел'),
    ('Петрова Анна Сергеевна', 'petrova@example.com', 'Бухгалтер', 'Финансы'),
    ('Сидоров Пётр Алексеевич', 'sidorov@example.com', 'Менеджер', 'Продажи');

INSERT INTO equipment (inventory_number, name, category, purchase_date,
                       current_status_id, current_condition_id) VALUES
    ('INV-0001', 'Ноутбук Dell Latitude 5540', 'Ноутбуки', '2024-01-15', 2, 2),
    ('INV-0002', 'Монитор LG 27UL850',         'Мониторы', '2023-11-02', 1, 2),
    ('INV-0003', 'Проектор Epson EB-X49',      'Проекторы', '2022-05-20', 3, 4);

-- Выдача ноутбука INV-0001 сотруднику Иванову
INSERT INTO equipment_loans (equipment_id, employee_id, issued_at, due_at,
                             condition_on_issue_id, issued_by) VALUES
    (1, 1, now() - interval '5 days', now() + interval '25 days', 2, 'admin');

INSERT INTO equipment_history (equipment_id, employee_id, operation, condition_id, comment) VALUES
    (1, 1, 'ISSUE', 2, 'Выдан ноутбук для работы из дома'),
    (2, NULL, 'CREATE', 2, 'Добавлен в реестр'),
    (3, NULL, 'REPAIR', 4, 'Отправлен в ремонт');

COMMIT;