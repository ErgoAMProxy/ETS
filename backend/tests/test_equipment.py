def _create_equipment(client, inv="INV-TEST-001"):
    return client.post("/equipment/", json={
        "inventory_number": inv,
        "name": "Тестовый ноутбук",
        "category": "Ноутбуки",
        "current_status_id": 1,
        "current_condition_id": 2,
    })


def test_create_equipment_201(client):
    resp = _create_equipment(client)
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["inventory_number"] == "INV-TEST-001"
    assert data["id"] > 0


def test_duplicate_inventory_409(client):
    _create_equipment(client, "INV-DUP")
    resp = _create_equipment(client, "INV-DUP")
    assert resp.status_code == 409


def test_get_equipment_by_inventory(client):
    _create_equipment(client, "INV-GET")
    resp = client.get("/equipment/INV-GET")
    assert resp.status_code == 200
    assert resp.json()["inventory_number"] == "INV-GET"


def test_get_equipment_not_found_404(client):
    resp = client.get("/equipment/INV-NOPE")
    assert resp.status_code == 404


def test_list_equipment(client):
    _create_equipment(client, "INV-L1")
    _create_equipment(client, "INV-L2")
    resp = client.get("/equipment/")
    assert resp.status_code == 200
    assert len(resp.json()) == 2