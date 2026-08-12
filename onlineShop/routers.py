from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

import schema as schema

from database import get_db
from services import (
    CartService,
    CatalogService,
    OrderService,
    UserService,
)


api_router = APIRouter()


user_router = APIRouter(
    prefix="/api/users",
    tags=["Users"],
)


@user_router.post(
    "/register",
    response_model=schema.UserOut,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    request: schema.UserCreate,
    db: Session = Depends(get_db),
):
    return UserService.register(request, db)


@user_router.post(
    "/login",
    response_model=schema.LoginResponse,
)
def login_user(
    request: schema.LoginRequest,
    db: Session = Depends(get_db),
):
    return UserService.login(request, db)



category_router = APIRouter(
    prefix="/api/categories",
    tags=["Categories"],
)


@category_router.get(
    "",
    response_model=list[schema.CategoryOut],
)
def list_categories(
    db: Session = Depends(get_db),
):
    return CatalogService.list_categories(db)


@category_router.post(
    "",
    response_model=schema.CategoryOut,
    status_code=status.HTTP_201_CREATED,
)
def create_category(
    request: schema.CategoryCreate,
    db: Session = Depends(get_db),
):
    return CatalogService.create_category(
        request,
        db,
    )


product_router = APIRouter(
    prefix="/api/products",
    tags=["Products"],
)


@product_router.get(
    "",
    response_model=list[schema.ProductOut],
)
def list_products(
    db: Session = Depends(get_db),
):
    return CatalogService.list_products(db)


@product_router.get(
    "/search",
    response_model=list[schema.ProductOut],
)
def search_products(
    name: str | None = Query(
        default=None,
        max_length=150,
    ),
    category: str | None = Query(
        default=None,
        max_length=100,
    ),
    db: Session = Depends(get_db),
):
    return CatalogService.search_products(
        name,
        category,
        db,
    )


@product_router.get(
    "/{product_id}",
    response_model=schema.ProductOut,
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
):
    return CatalogService.get_product(
        product_id,
        db,
    )


@product_router.post(
    "",
    response_model=schema.ProductOut,
    status_code=status.HTTP_201_CREATED,
)
def create_product(
    request: schema.ProductCreate,
    db: Session = Depends(get_db),
):
    return CatalogService.create_product(
        request,
        db,
    )


cart_router = APIRouter(
    prefix="/api/cart",
    tags=["Cart"],
)


@cart_router.get(
    "/{user_id}/summary",
    response_model=schema.CartSummary,
)
def cart_summary(
    user_id: int,
    db: Session = Depends(get_db),
):
    return CartService.summary(
        user_id,
        db,
    )


@cart_router.get(
    "/{user_id}",
    response_model=list[schema.CartItemView],
)
def view_cart(
    user_id: int,
    db: Session = Depends(get_db),
):
    return CartService.view(
        user_id,
        db,
    )


@cart_router.post(
    "/add",
    response_model=schema.CartItemView,
    status_code=status.HTTP_201_CREATED,
)
def add_to_cart(
    request: schema.CartAdd,
    db: Session = Depends(get_db),
):
    return CartService.add(
        request,
        db,
    )


@cart_router.put(
    "/update/{cart_item_id}",
    response_model=schema.CartItemView,
)
def update_cart(
    cart_item_id: int,
    request: schema.CartUpdate,
    db: Session = Depends(get_db),
):
    return CartService.update(
        cart_item_id,
        request,
        db,
    )


@cart_router.delete(
    "/remove/{cart_item_id}",
    response_class=PlainTextResponse,
)
def remove_from_cart(
    cart_item_id: int,
    db: Session = Depends(get_db),
):
    return CartService.remove(
        cart_item_id,
        db,
    )


order_router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"],
)


@order_router.post(
    "/checkout",
    response_model=schema.OrderOut,
    status_code=status.HTTP_201_CREATED,
)
def checkout(
    request: schema.CheckoutRequest,
    db: Session = Depends(get_db),
):
    return OrderService.checkout(
        request,
        db,
    )


@order_router.get(
    "/details/{order_id}",
    response_model=schema.OrderOut,
)
def order_details(
    order_id: int,
    db: Session = Depends(get_db),
):
    return OrderService.details(
        order_id,
        db,
    )


@order_router.get(
    "/{user_id}",
    response_model=list[schema.OrderOut],
)
def order_history(
    user_id: int,
    db: Session = Depends(get_db),
):
    return OrderService.history(
        user_id,
        db,
    )


api_router.include_router(user_router)
api_router.include_router(category_router)
api_router.include_router(product_router)
api_router.include_router(cart_router)
api_router.include_router(order_router)