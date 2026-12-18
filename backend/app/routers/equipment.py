
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(
    prefix="/equipment",
    tags=["Оборудование"]
)


# Временная модель оборудования
class Equipment(BaseModel):
    inventory_number: str
    name: str
    category: str
    condition: str
    status: str = "available"


# Временное хранилище
equipment_db: list[Equipment] = []


# Получить список оборудования
@router.get("/")
def get_equipment():
    return equipment_db


# Получить оборудование по инвентарному номеру
@router.get("/{inventory_number}")
def get_equipment_by_inventory(inventory_number: str):
    for item in equipment_db:
        if item.inventory_number == inventory_number:
            return item

    raise HTTPException(
        status_code=404,
        detail="Оборудование не найдено"
    )


# Добавить оборудование
@router.post("/")
def add_equipment(item: Equipment):
    for existing in equipment_db:
        if existing.inventory_number == item.inventory_number:
            raise HTTPException(
                status_code=409,
                detail="Такой инвентарный номер уже существует"
            )

    equipment_db.append(item)
    return {
        "message": "Оборудование добавлено",
        "equipment": item
    }
