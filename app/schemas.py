from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: Optional[str] = None
    currency: str = "USD"


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    currency: str

    model_config = ConfigDict(from_attributes=True)


class StockCreate(BaseModel):
    symbol: str
    name: str
    sector: Optional[str] = None
    current_price: float = 0


class StockResponse(BaseModel):
    id: int
    symbol: str
    name: str
    sector: Optional[str]
    current_price: float

    model_config = ConfigDict(from_attributes=True)


class PortfolioCreate(BaseModel):
    name: str
    description: Optional[str] = None
    cash_balance: float = 0


class PortfolioResponse(BaseModel):
    id: int
    user_id: int
    name: str
    description: Optional[str]
    total_value: float
    cash_balance: float

    model_config = ConfigDict(from_attributes=True)


class HoldingCreate(BaseModel):
    portfolio_id: int
    stock_id: int
    quantity: int
    average_cost: float


class HoldingResponse(BaseModel):
    id: int
    portfolio_id: int
    stock_id: int
    quantity: int
    average_cost: float
    current_value: float
    profit_loss: float

    model_config = ConfigDict(from_attributes=True)


class TransactionCreate(BaseModel):
    portfolio_id: int
    stock_id: Optional[int] = None

    transaction_type: str

    quantity: int = Field(default=0, ge=0)
    price: float = Field(default=0, ge=0)
    total_amount: float = Field(default=0, ge=0)
    commission: float = Field(default=0, ge=0)

    notes: Optional[str] = None


class TransactionResponse(BaseModel):
    id: int
    user_id: int
    portfolio_id: int
    stock_id: Optional[int]
    transaction_type: str
    quantity: int
    price: float
    total_amount: float
    commission: float
    notes: Optional[str]

    model_config = ConfigDict(from_attributes=True)
class PriceAlertCreate(BaseModel):
    stock_id: int
    target_price: float = Field(gt=0)
    condition: str


class PriceAlertResponse(BaseModel):
    id: int
    user_id: int
    stock_id: int
    target_price: float
    condition: str
    is_active: bool
    triggered_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)