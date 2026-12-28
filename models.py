from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class PartyOrder(Base):
    __tablename__ = "party_orders"

    id = Column(Integer, primary_key=True, index=True)
    party_name = Column(String, nullable=False)
    grade_size = Column(String, nullable=False)
    order_qty_mt = Column(Float, nullable=False)
    selling_price_per_mt = Column(Float, nullable=False)
    estimated_cost_per_mt = Column(Float, nullable=False)

    allocations = relationship(
        "OrderAllocation", back_populates="order", cascade="all, delete-orphan"
    )


class DailyProductionLog(Base):
    __tablename__ = "daily_production_logs"

    id = Column(Integer, primary_key=True, index=True)
    log_date = Column(Date, unique=True, nullable=False)

    raw_material_issued_mt = Column(Float, nullable=False)
    achieved_output_mt = Column(Float, nullable=False)
    scrap_generated_mt = Column(Float, default=0.0)
    scrap_rate_per_mt = Column(Float, default=0.0)

    workers_count = Column(Integer, nullable=False)
    avg_wage_per_worker = Column(Float, nullable=False)

    machines_used = Column(String, nullable=False)
    machine_hours_total = Column(Float, nullable=False)
    eb_units_kwh = Column(Float, nullable=False)
    eb_rate_per_kwh = Column(Float, nullable=False)
    eb_fixed_charge_daily = Column(Float, default=0.0)

    raw_material_cost = Column(Float, nullable=False)
    consumables_cost = Column(Float, default=0.0)
    other_charges = Column(Float, default=0.0)

    tomorrow_plan = Column(String, default="")

    allocations = relationship(
        "OrderAllocation", back_populates="daily_log", cascade="all, delete-orphan"
    )


class OrderAllocation(Base):
    __tablename__ = "order_allocations"

    id = Column(Integer, primary_key=True, index=True)
    daily_log_id = Column(Integer, ForeignKey("daily_production_logs.id"), nullable=False)
    order_id = Column(Integer, ForeignKey("party_orders.id"), nullable=False)
    allocated_qty_mt = Column(Float, nullable=False)
    dispatched_qty_mt = Column(Float, default=0.0)

    daily_log = relationship("DailyProductionLog", back_populates="allocations")
    order = relationship("PartyOrder", back_populates="allocations")
