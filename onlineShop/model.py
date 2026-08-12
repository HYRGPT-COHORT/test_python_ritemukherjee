from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )
    password_hash = Column(
        "password",
        String(255),
        nullable=False,
    )
    mobile = Column(String(15), nullable=False)

    cart_items = relationship(
        "CartItem",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    orders = relationship(
        "Order",
        back_populates="user",
        cascade="all, delete-orphan",
    )


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(
        "category_name",
        String(100),
        unique=True,
        nullable=False,
    )

    products = relationship(
        "Product",
        back_populates="category",
        cascade="all, delete-orphan",
    )


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(
        "product_name",
        String(150),
        unique=True,
        nullable=False,
    )
    description = Column(String(500), nullable=False)
    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=False,
    )
    price = Column(Numeric(12, 2), nullable=False)
    available_quantity = Column(Integer, nullable=False)
    product_url = Column(String(500), nullable=True)

    category = relationship(
        "Category",
        back_populates="products",
    )

    cart_items = relationship(
        "CartItem",
        back_populates="product",
    )

    order_details = relationship(
        "OrderDetail",
        back_populates="product",
    )


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
    )
    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False,
    )
    quantity = Column(Integer, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "product_id",
            name="uq_cart_user_product",
        ),
    )

    user = relationship(
        "User",
        back_populates="cart_items",
    )

    product = relationship(
        "Product",
        back_populates="cart_items",
    )


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
    )
    order_date = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )
    payment_method = Column(
        String(20),
        nullable=False,
    )
    total_amount = Column(
        Numeric(12, 2),
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="orders",
    )

    details = relationship(
        "OrderDetail",
        back_populates="order",
        cascade="all, delete-orphan",
    )


class OrderDetail(Base):
    __tablename__ = "order_details"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False,
    )
    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False,
    )
    quantity = Column(Integer, nullable=False)
    price = Column(
        Numeric(12, 2),
        nullable=False,
    )

    order = relationship(
        "Order",
        back_populates="details",
    )

    product = relationship(
        "Product",
        back_populates="order_details",
    )