from datetime import UTC, datetime
from sqlalchemy import CheckConstraint, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), default="engineer", nullable=False)


class Plant(Base):
    __tablename__ = "plants"
    __table_args__ = (CheckConstraint("dc_capacity_kw > 0", name="ck_plants_capacity_pos"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    region: Mapped[str] = mapped_column(String(80), nullable=False)
    dc_capacity_kw: Mapped[float] = mapped_column(Float, nullable=False)
    tilt_deg: Mapped[float] = mapped_column(Float, default=28.0, nullable=False)
    commissioned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))


class Inverter(Base):
    __tablename__ = "inverters"
    __table_args__ = (CheckConstraint("rated_kw > 0", name="ck_inverters_rated_pos"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    plant_id: Mapped[int] = mapped_column(ForeignKey("plants.id", ondelete="CASCADE"), nullable=False)
    serial_number: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)
    model: Mapped[str] = mapped_column(String(80), nullable=False)
    rated_kw: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="online", nullable=False)


class InverterTelemetry(Base):
    __tablename__ = "inverter_telemetry"
    __table_args__ = (
        CheckConstraint("irradiance_wm2 >= 0", name="ck_telemetry_irr_nonneg"),
        CheckConstraint("dc_power_kw >= 0", name="ck_telemetry_dc_nonneg"),
        CheckConstraint("ac_power_kw >= 0", name="ck_telemetry_ac_nonneg"),
        Index("ix_telemetry_inv_recorded", "inverter_id", "recorded_at"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    inverter_id: Mapped[int] = mapped_column(ForeignKey("inverters.id", ondelete="CASCADE"), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
    irradiance_wm2: Mapped[float] = mapped_column(Float, nullable=False)
    dc_power_kw: Mapped[float] = mapped_column(Float, nullable=False)
    ac_power_kw: Mapped[float] = mapped_column(Float, nullable=False)
    module_temp_c: Mapped[float] = mapped_column(Float, nullable=False)
    efficiency_pct: Mapped[float] = mapped_column(Float, nullable=False)
    performance_ratio: Mapped[float] = mapped_column(Float, nullable=False)
    fault_code: Mapped[str] = mapped_column(String(40), default="NONE", nullable=False)


class MaintenanceTicket(Base):
    __tablename__ = "maintenance_tickets"
    __table_args__ = (Index("ix_tickets_inv_status", "inverter_id", "status"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    inverter_id: Mapped[int] = mapped_column(ForeignKey("inverters.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    severity: Mapped[str] = mapped_column(String(24), default="high", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="open", nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
