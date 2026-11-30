from datetime import date
from typing import Literal

from pydantic import BaseModel, Field
from models import Product


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3)


class RegisterResponse(BaseModel):
    id: int
    username: str
    generated_password: str


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserPublic(BaseModel):
    id: int
    username: str
    is_admin: bool
    is_blocked: bool


class PasswordChange(BaseModel):
    old_password: str
    new_password: str = Field(min_length=8)


class OrderLineCreate(BaseModel):
    product_id: int | None = None
    menu_id: int | None = None
    quantity: int = Field(default=1, gt=0)


class OrderCreate(BaseModel):
    pickup_date: str
    lines: list[OrderLineCreate]


class ProductCreate(BaseModel):
    name: str = Field(min_length=1)
    description: str | None = None
    price: float = Field(ge=0)
    stock: int = Field(default=0, ge=0)
    is_available: bool = True

class ProductUpdate(BaseModel):
    name: str = Field(min_length=1)
    description: str | None = None
    price: float = Field(ge=0)
    stock: int = Field(ge=0)
    is_available: bool

class ProductStockUpdate(BaseModel):
    stock: int = Field(ge=0)

class MenuDetail(BaseModel):
    id: int
    name: str
    description: str | None = None
    price: float
    available_from: str
    available_to: str
    products: list[Product] = []

class MenuCreate(BaseModel):
    name: str = Field(min_length=1)
    description: str | None = None
    price: float = Field(ge=0)
    available_from: date
    available_to: date
    product_ids: list[int] = Field(min_length=1)

class MenuUpdate(BaseModel):
    name: str = Field(min_length=1)
    description: str | None = None
    price: float = Field(ge=0)
    available_from: date
    available_to: date
    product_ids: list[int] = Field(min_length=1)

class MenuAvailabilityUpdate(BaseModel):
    period: Literal["day", "week", "permanent"]
    start_date: date | None = None