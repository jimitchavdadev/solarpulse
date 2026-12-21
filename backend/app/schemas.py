from typing import Literal
from pydantic import BaseModel, EmailStr, Field


class LoginReq(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TelemetryReq(BaseModel):
    serial_number: str = Field(min_length=1, max_length=60)
    irradiance_wm2: float = Field(ge=0, le=1500, allow_inf_nan=False)
    dc_power_kw: float = Field(ge=0, le=100000, allow_inf_nan=False)
    ac_power_kw: float = Field(ge=0, le=100000, allow_inf_nan=False)
    module_temp_c: float = Field(ge=-30, le=120, allow_inf_nan=False)


class TicketUpdateReq(BaseModel):
    status: Literal["open", "acknowledged", "resolved"]
    notes: str | None = Field(default=None, max_length=1000)
