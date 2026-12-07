from sqlmodel import SQLModel, Field
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel

# Database Models (SQLAlchemy/SQLModel tables)
class MenuItem(SQLModel, table=True):
    __tablename__ = "menu_items"  # Explicit table name
    
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    price: float
    is_available: bool = Field(default=True)
    description: Optional[str] = None
    category: Optional[str] = None

class Order(SQLModel, table=True):
    __tablename__ = "orders"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    total_amount: float
    customer_name: Optional[str] = None
    status: str = Field(default="pending")
    items_json: Optional[str] = None  # Store items as JSON string instead of relationship

# API Request/Response Models (Not database tables)
class OrderItemRequest(BaseModel):
    menu_item_id: int
    quantity: int
    name: Optional[str] = None
    price: Optional[float] = None

class OrderRequest(BaseModel):
    items: List[OrderItemRequest]
    total_amount: float
    customer_name: Optional[str] = None

#python -m uvicorn main:app --reload --port 8001