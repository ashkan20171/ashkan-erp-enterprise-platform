from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class SalesOrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)
    unit_price: Decimal | None = Field(default=None, ge=0)

class SalesOrderCreate(BaseModel):
    customer_id: int
    items: list[SalesOrderItemCreate] = Field(min_length=1)
    note: str | None = None

class SalesOrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    line_total: Decimal

class SalesOrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    order_no: str
    customer_id: int
    status: str
    total: Decimal
    created_by: str
    created_at: datetime
    items: list[SalesOrderItemOut] = []

class StockMovementCreate(BaseModel):
    product_id: int
    movement_type: str = Field(pattern='^(receipt|issue|adjustment)$')
    quantity: int = Field(gt=0)
    note: str | None = None

class StockMovementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    movement_no: str
    product_id: int
    movement_type: str
    quantity: int
    reference_type: str | None
    reference_id: str | None
    note: str | None
    created_by: str
    created_at: datetime

class OperationsSummary(BaseModel):
    customers: int
    products: int
    sales_orders: int
    stock_movements: int
    low_stock_products: int
