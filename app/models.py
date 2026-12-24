from sqlalchemy import (
    BigInteger, Boolean, CheckConstraint, Column, Date, DateTime,
    ForeignKey, Index, SmallInteger, String, Text, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class EquipmentStatus(Base):
    __tablename__ = "equipment_statuses"

    id = Column(SmallInteger, primary_key=True)
    code = Column(String(30), unique=True, nullable=False)
    title = Column(String(100), nullable=False)


class EquipmentCondition(Base):
    __tablename__ = "equipment_conditions"

    id = Column(SmallInteger, primary_key=True)
    code = Column(String(30), unique=True, nullable=False)
    title = Column(String(100), nullable=False)


class Employee(Base):
    __tablename__ = "employees"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    full_name = Column(String(200), nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    position = Column(String(150))
    department = Column(String(150))
    is_active = Column(Boolean, nullable=False, default=True, server_default="true")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    loans = relationship("EquipmentLoan", back_populates="employee")
    history = relationship("EquipmentHistory", back_populates="employee")

    __table_args__ = (
        CheckConstraint("length(trim(full_name)) > 0", name="chk_employee_full_name_nonempty"),
        CheckConstraint("length(email) > 3 AND email LIKE '%@%.%'", name="chk_employee_email_valid"),
    )


class Equipment(Base):
    __tablename__ = "equipment"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    inventory_number = Column(String(50), unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    category = Column(String(100))
    purchase_date = Column(Date)
    current_status_id = Column(SmallInteger, ForeignKey("equipment_statuses.id"), nullable=False)
    current_condition_id = Column(SmallInteger, ForeignKey("equipment_conditions.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    loans = relationship("EquipmentLoan", back_populates="equipment")
    history = relationship("EquipmentHistory", back_populates="equipment")

    __table_args__ = (
        CheckConstraint("length(trim(inventory_number)) > 0", name="chk_equipment_inv_nonempty"),
        CheckConstraint("length(trim(name)) > 0", name="chk_equipment_name_nonempty"),
        Index("idx_equipment_status", "current_status_id"),
        Index("idx_equipment_condition", "current_condition_id"),
    )


class EquipmentLoan(Base):
    __tablename__ = "equipment_loans"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    equipment_id = Column(BigInteger, ForeignKey("equipment.id", ondelete="RESTRICT"), nullable=False)
    employee_id = Column(BigInteger, ForeignKey("employees.id", ondelete="RESTRICT"), nullable=False)
    issued_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    due_at = Column(DateTime(timezone=True))
    returned_at = Column(DateTime(timezone=True))
    condition_on_issue_id = Column(SmallInteger, ForeignKey("equipment_conditions.id"), nullable=False)
    condition_on_return_id = Column(SmallInteger, ForeignKey("equipment_conditions.id"))
    issued_by = Column(String(200))
    comment = Column(Text)

    equipment = relationship("Equipment", back_populates="loans")
    employee = relationship("Employee", back_populates="loans")

    __table_args__ = (
        CheckConstraint("due_at IS NULL OR due_at > issued_at", name="chk_loan_due_after_issue"),
        CheckConstraint("returned_at IS NULL OR returned_at >= issued_at", name="chk_loan_return_after_issue"),
        CheckConstraint(
            "returned_at IS NULL OR condition_on_return_id IS NOT NULL",
            name="chk_loan_return_has_condition",
        ),
        CheckConstraint(
            "returned_at IS NOT NULL OR condition_on_return_id IS NULL",
            name="chk_loan_return_not_without_date",
        ),
        Index("idx_loans_employee", "employee_id"),
        Index("idx_loans_equipment", "equipment_id"),
        Index("idx_loans_returned_at", "returned_at"),
        Index(
            "uq_equipment_active_loan",
            "equipment_id",
            unique=True,
            postgresql_where=Column("returned_at").is_(None),
        ),
    )


class EquipmentHistory(Base):
    __tablename__ = "equipment_history"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    equipment_id = Column(BigInteger, ForeignKey("equipment.id", ondelete="RESTRICT"), nullable=False)
    employee_id = Column(BigInteger, ForeignKey("employees.id", ondelete="SET NULL"))
    operation = Column(String(30), nullable=False)
    condition_id = Column(SmallInteger, ForeignKey("equipment_conditions.id"))
    comment = Column(Text)
    performed_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    equipment = relationship("Equipment", back_populates="history")
    employee = relationship("Employee", back_populates="history")

    __table_args__ = (
        CheckConstraint(
            "operation IN ('CREATE','UPDATE','ISSUE','RETURN',"
            "'STATUS_CHANGE','CONDITION_CHANGE','REPAIR','DECOMMISSION')",
            name="chk_history_operation",
        ),
        Index("idx_history_equipment", "equipment_id", "performed_at"),
        Index("idx_history_employee", "employee_id"),
        Index("idx_history_operation", "operation"),
    )