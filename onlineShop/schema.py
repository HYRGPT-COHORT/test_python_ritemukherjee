from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=100,
    )
    email: EmailStr
    password: str = Field(
        min_length=8,
        max_length=100,
    )
    mobile: str = Field(
        pattern=r"^\d{10,15}$",
    )


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=1,
        max_length=100,
    )


class UserOut(ORMModel):
    id: int
    name: str
    email: EmailStr
    mobile: str


class LoginResponse(BaseModel):
    message: str
    user: UserOut


class CategoryCreate(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=100,
    )


class CategoryOut(ORMModel):
    id: int
    name: str


class ProductCreate(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=150,
    )
    description: str = Field(
        min_length=1,
        max_length=500,
    )
    category_id: int = Field(gt=0)
    price: Decimal = Field(gt=0)
    available_quantity: int = Field(ge=0)
    product_url: str | None = Field(
        default=None,
        max_length=500,
    )


class ProductOut(ORMModel):
    id: int
    name: str
    description: str
    category_id: int
    price: Decimal
    available_quantity: int
    product_url: str | None = None


class CartAdd(BaseModel):
    user_id: int = Field(gt=0)
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class CartUpdate(BaseModel):
    quantity: int = Field(gt=0)


class CartItemView(BaseModel):
    cart_item_id: int
    product_id: int
    product_name: str
    quantity: int
    unit_price: Decimal
    line_total: Decimal


class CartSummary(BaseModel):
    user_id: int
    items: list[CartItemView]
    total_amount: Decimal


PaymentMethod = Literal["CARD", "UPI", "COD"]


class CheckoutRequest(BaseModel):
    user_id: int = Field(gt=0)
    payment_method: PaymentMethod


class OrderDetailOut(ORMModel):
    id: int
    product_id: int
    quantity: int
    price: Decimal


class OrderOut(ORMModel):
    id: int
    user_id: int
    order_date: datetime
    payment_method: str
    total_amount: Decimal
    details: list[OrderDetailOut] = Field(
        default_factory=list,
    )