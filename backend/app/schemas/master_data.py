from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

class CustomerCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=180)
    email: str | None = None
    phone: str | None = None
    status: str = 'active'
    credit_limit: Decimal = Field(default=0, ge=0)

class CustomerUpdate(CustomerCreate):
    pass

class CustomerOut(CustomerCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int

class ProductCreate(BaseModel):
    sku: str = Field(min_length=2, max_length=60)
    name: str = Field(min_length=2, max_length=180)
    category: str = 'عمومی'
    unit: str = 'عدد'
    price: Decimal = Field(default=0, ge=0)
    stock: int = Field(default=0, ge=0)
    min_stock: int = Field(default=0, ge=0)
    active: bool = True

class ProductUpdate(ProductCreate):
    pass

class ProductOut(ProductCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
