from datetime import datetime, date as dt_date
from pydantic import BaseModel, Field

class MarketOrder(BaseModel):
    order_id: int
    type_id: int
    location_id: int
    system_id: int
    price: float = Field(..., ge=0)
    volume_total: int = Field(..., ge=1)
    volume_remain: int = Field(..., ge=0)
    min_volume: int = Field(default=1)
    is_buy_order: bool
    duration: int
    issued: datetime
    range: str

class MarketHistory(BaseModel):
    date: dt_date
    order_count: int
    volume: int
    highest: float
    average: float
    lowest: float