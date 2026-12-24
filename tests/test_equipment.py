def _create_equipment(client, inv="INV-TEST-001", **overrides):
    payload = {
        "inventory_number": inv,
        "name": "Тестовый ноутбук",
        "category": "Ноутбуки",
        "current_status_id": 1,
        "current_condition_id": 2,
    }
    payload.update(overrides)
    return client.post("/equipment/", json=payload)


def test_root_redirects_to_site(client):
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/site"


def test_site_page_is_served(client):
    response = client.get("/site")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "оборудование" in response.text.lower()


def test_create_equipment_201(client):
    response = _create_equipment(client)
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["inventory_number"] == "INV-TEST-001"
    assert data["name"] == "Тестовый ноутбук"
    assert data["id"] > 0


def test_create_equipment_with_purchase_date(client):
    response = _create_equipment(client, purchase_date="2025-01-15")
    assert response.status_code == 201, response.text
    assert response.json()["purchase_date"] == "2025-01-15"


def test_duplicate_inventory_409(client):
    assert _create_equipment(client, "INV-DUP").status_code == 201
    assert _create_equipment(client, "INV-DUP").status_code == 409


def test_get_equipment_by_inventory(client):
    _create_equipment(client, "INV-GET")
    response = client.get("/equipment/INV-GET")
    assert response.status_code == 200
    assert response.json()["inventory_number"] == "INV-GET"


def test_get_equipment_not_found_404(client):
    response = client.get("/equipment/INV-NOPE")
    assert response.status_code == 404
    assert response.json()["detail"] == "Оборудование не найдено"


def test_list_equipment(client):
    _create_equipment(client, "INV-L1")
    _create_equipment(client, "INV-L2")
    response = client.get("/equipment/")
    assert response.status_code == 200
    assert [item["inventory_number"] for item in response.json()] == ["INV-L1", "INV-L2"]


def test_invalid_status_is_rejected(client):
    response = _create_equipment(client, "INV-BAD-STATUS", current_status_id=999)
    assert response.status_code == 400
    assert response.json()["detail"] == "Неверный статус оборудования"


def test_invalid_condition_is_rejected(client):
    response = _create_equipment(client, "INV-BAD-CONDITION", current_condition_id=999)
    assert response.status_code == 400
    assert response.json()["detail"] == "Неверное состояние оборудования"


def test_required_fields_are_validated(client):
    response = client.post("/equipment/", json={
        "inventory_number": "",
        "name": "Без инвентарного номера",
        "current_status_id": 1,
        "current_condition_id": 2,
    })
    assert response.status_code == 422


def test_create_writes_history(client, seed):
    response = _create_equipment(client, "INV-HISTORY")
    assert response.status_code == 201
    from app.models import EquipmentHistory
    history = seed.query(EquipmentHistory).filter_by(equipment_id=response.json()["id"]).one()
    assert history.operation == "CREATE"
    assert history.comment == "Добавлено в реестр"
