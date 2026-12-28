from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database import Base


class AppUser(Base):
    __tablename__ = "app_users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False)  # "admin" or "user"
    is_active = Column(Boolean, default=True)


class DesignationMaster(Base):
    __tablename__ = "designation_masters"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    min_wage_per_day = Column(Float, nullable=False)


class MachineMaster(Base):
    __tablename__ = "machine_masters"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    machine_type = Column(String, default="Production")  # Production / Vehicle


class ConsumableMaster(Base):
    __tablename__ = "consumable_masters"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    unit = Column(String, default="kg")
    admin_rate = Column(Float, nullable=False)


class SizeMaster(Base):
    __tablename__ = "size_masters"
    id = Column(Integer, primary_key=True, index=True)
    label = Column(String, unique=True, nullable=False)
    category = Column(String, default="Both")  # Both / Black Bar / Bright Bar / Customer / Process


class DailyReportHeader(Base):
    __tablename__ = "daily_report_headers"
    id = Column(Integer, primary_key=True, index=True)
    report_date = Column(Date, unique=True, nullable=False)
    remark = Column(String, default="")

    rm_grade_size = Column(String, default="")
    bright_bar_size = Column(String, default="")
    rm_issued_mt = Column(Float, default=0.0)
    rm_rate_per_mt = Column(Float, default=0.0)
    finished_qty_mt = Column(Float, default=0.0)

    eb_units = Column(Float, default=0.0)
    solar_units = Column(Float, default=0.0)
    d4_shed_units = Column(Float, default=0.0)
    ho_units = Column(Float, default=0.0)
    export_to_eb_units = Column(Float, default=0.0)
    eb_amount_per_day = Column(Float, default=0.0)

    hydra_hours = Column(Float, default=0.0)
    hydra_meter_reading = Column(Float, default=0.0)
    hydra_diesel_cost = Column(Float, default=0.0)
    maintenance_cost = Column(Float, default=0.0)
    maintenance_notes = Column(String, default="")

    peeled_scrap_mt = Column(Float, default=0.0)
    end_cut_scrap_mt = Column(Float, default=0.0)
    scrap_rate_per_mt = Column(Float, default=0.0)

    sales_value = Column(Float, default=0.0)

    machine_rows = relationship("DailyMachineEntry", back_populates="report", cascade="all, delete-orphan")
    worker_rows = relationship("DailyWorkerEntry", back_populates="report", cascade="all, delete-orphan")
    consumable_rows = relationship("DailyConsumableEntry", back_populates="report", cascade="all, delete-orphan")
    stock_rows = relationship("DailyStockDispatchEntry", back_populates="report", cascade="all, delete-orphan")
    balance_batches = relationship("DispatchBalanceBatch", back_populates="report", cascade="all, delete-orphan")


class DispatchBalanceBatch(Base):
    __tablename__ = "dispatch_balance_batches"
    id = Column(Integer, primary_key=True, index=True)
    batch_code = Column(String, unique=True, index=True, nullable=False)
    report_id = Column(Integer, ForeignKey("daily_report_headers.id"), nullable=False)
    customer_name = Column(String, nullable=False)
    process_name = Column(String, nullable=False)
    bright_bar_size = Column(String, default="")
    produced_mt = Column(Float, default=0.0)
    dispatched_mt = Column(Float, default=0.0)
    unit_cost_per_mt = Column(Float, default=0.0)
    selling_rate_per_mt = Column(Float, default=0.0)
    status = Column(String, default="OPEN")  # OPEN / CLOSED
    closed_date = Column(Date, nullable=True)
    closed_sales_value = Column(Float, default=0.0)
    closed_pnl = Column(Float, default=0.0)
    report = relationship("DailyReportHeader", back_populates="balance_batches")
    settlements = relationship("DispatchSettlementLog", back_populates="batch", cascade="all, delete-orphan")


class DispatchSettlementLog(Base):
    __tablename__ = "dispatch_settlement_logs"
    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(Integer, ForeignKey("dispatch_balance_batches.id"), nullable=False)
    batch_code = Column(String, nullable=False)
    settlement_date = Column(Date, nullable=False)
    delivered_mt = Column(Float, default=0.0)
    remaining_mt_after = Column(Float, default=0.0)
    invoice_rate_per_mt = Column(Float, default=0.0)
    unit_cost_per_mt = Column(Float, default=0.0)
    settlement_pnl = Column(Float, default=0.0)
    batch = relationship("DispatchBalanceBatch", back_populates="settlements")


class DailyMachineEntry(Base):
    __tablename__ = "daily_machine_entries"
    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("daily_report_headers.id"), nullable=False)
    machine_name = Column(String, nullable=False)
    qty_mt = Column(Float, default=0.0)
    running_hours = Column(Float, default=0.0)
    ideal_hours = Column(Float, default=0.0)
    remark = Column(String, default="")
    report = relationship("DailyReportHeader", back_populates="machine_rows")


class DailyWorkerEntry(Base):
    __tablename__ = "daily_worker_entries"
    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("daily_report_headers.id"), nullable=False)
    designation = Column(String, nullable=False)
    headcount = Column(Integer, default=0)
    wage_per_day = Column(Float, default=0.0)
    report = relationship("DailyReportHeader", back_populates="worker_rows")


class DailyConsumableEntry(Base):
    __tablename__ = "daily_consumable_entries"
    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("daily_report_headers.id"), nullable=False)
    consumable_name = Column(String, nullable=False)
    qty = Column(Float, default=0.0)
    rate = Column(Float, default=0.0)
    report = relationship("DailyReportHeader", back_populates="consumable_rows")


class DailyStockDispatchEntry(Base):
    __tablename__ = "daily_stock_dispatch_entries"
    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("daily_report_headers.id"), nullable=False)
    section = Column(String, default="DISPATCH")
    process_name = Column(String, default="P+R")
    customer_name = Column(String, default="DIRECT SALE")
    on_date_qty = Column(Float, default=0.0)
    black_bar_stock = Column(Float, default=0.0)
    wip_stock = Column(Float, default=0.0)
    bright_bar_stock = Column(Float, default=0.0)
    dispatch_on_date = Column(Float, default=0.0)
    report = relationship("DailyReportHeader", back_populates="stock_rows")
