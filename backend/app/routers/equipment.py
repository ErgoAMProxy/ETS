from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    Equipment,
    EquipmentCondition,
    EquipmentHistory,
    EquipmentStatus,
)
from app.schemas import EquipmentCreate, EquipmentRead

router = APIRouter(
    prefix="/equipment",
    tags=["Оборудование"],
)


@router.get("/", response_model=list[EquipmentRead])
def get_equipment(db: Session = Depends(get_db)):
    return db.query(Equipment).order_by(Equipment.id).all()


@router.get("/{inventory_number}", response_model=EquipmentRead)
def get_equipment_by_inventory(
    inventory_number: str, db: Session = Depends(get_db)
):
    item = (
        db.query(Equipment)
        .filter(Equipment.inventory_number == inventory_number)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")
    return item


@router.post("/", response_model=EquipmentRead, status_code=201)
def add_equipment(item: EquipmentCreate, db: Session = Depends(get_db)):
    # Проверка уникальности инвентарного номера
    if (
        db.query(Equipment)
        .filter(Equipment.inventory_number == item.inventory_number)
        .first()
    ):
        raise HTTPException(
            status_code=409,
            detail="Такой инвентарный номер уже существует",
        )

    # Проверка ссылочной целостности справочников
    if (
        not db.query(EquipmentStatus)
        .filter(EquipmentStatus.id == item.current_status_id)
        .first()
    ):
        raise HTTPException(
            status_code=400, detail="Неверный статус оборудования"
        )

    if (
        not db.query(EquipmentCondition)
        .filter(EquipmentCondition.id == item.current_condition_id)
        .first()
    ):
        raise HTTPException(
            status_code=400, detail="Неверное состояние оборудования"
        )

    # Создание записи оборудования
    eq = Equipment(**item.model_dump())
    db.add(eq)
    db.flush()  # получаем eq.id до commit

    # Запись в историю операций
    db.add(
        EquipmentHistory(
            equipment_id=eq.id,
            operation="CREATE",
            condition_id=item.current_condition_id,
            comment="Добавлено в реестр",
        )
    )

    db.commit()
    db.refresh(eq)
    return eq