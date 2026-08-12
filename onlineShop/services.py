from decimal import Decimal

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

import model
import repositories as repo
import schema as schema

from utils import AppError, hash_password, verify_password


class UserService:
    @staticmethod
    def register(
        data: schema.UserCreate,
        db: Session,
    ):
        name = data.name.strip()
        email = str(data.email).lower()

        if not name:
            raise AppError(
                400,
                "Name cannot be empty",
            )

        if repo.get_user_by_email(db, email):
            raise AppError(
                409,
                "Email is already registered",
            )

        user = model.User(
            name=name,
            email=email,
            password_hash=hash_password(data.password),
            mobile=data.mobile,
        )

        try:
            db.add(user)
            db.commit()
            db.refresh(user)
            return user

        except IntegrityError as exc:
            db.rollback()
            raise AppError(
                409,
                "Email is already registered",
            ) from exc

    @staticmethod
    def login(
        data: schema.LoginRequest,
        db: Session,
    ):
        email = str(data.email).lower()
        user = repo.get_user_by_email(db, email)

        if not user or not verify_password(
            data.password,
            user.password_hash,
        ):
            raise AppError(
                401,
                "Invalid email or password",
            )

        return schema.LoginResponse(
            message="Login successful",
            user=schema.UserOut.model_validate(user),
        )


class CatalogService:
    @staticmethod
    def create_category(
        data: schema.CategoryCreate,
        db: Session,
    ):
        name = data.name.strip()

        if not name:
            raise AppError(
                400,
                "Category name cannot be empty",
            )

        if repo.get_category_by_name(db, name):
            raise AppError(
                409,
                "Category already exists",
            )

        category = model.Category(name=name)

        try:
            db.add(category)
            db.commit()
            db.refresh(category)
            return category

        except IntegrityError as exc:
            db.rollback()
            raise AppError(
                409,
                "Category already exists",
            ) from exc

    @staticmethod
    def list_categories(db: Session):
        return repo.list_categories(db)

    @staticmethod
    def create_product(
        data: schema.ProductCreate,
        db: Session,
    ):
        name = data.name.strip()
        description = data.description.strip()

        if not name:
            raise AppError(
                400,
                "Product name cannot be empty",
            )

        if not description:
            raise AppError(
                400,
                "Product description cannot be empty",
            )

        if not repo.get_category(db, data.category_id):
            raise AppError(
                404,
                "Category not found",
            )

        if repo.get_product_by_name(db, name):
            raise AppError(
                409,
                "Product already exists",
            )

        product = model.Product(
            name=name,
            description=description,
            category_id=data.category_id,
            price=data.price,
            available_quantity=data.available_quantity,
            product_url=data.product_url,
        )

        try:
            db.add(product)
            db.commit()
            db.refresh(product)
            return product

        except IntegrityError as exc:
            db.rollback()
            raise AppError(
                409,
                "Product already exists",
            ) from exc

    @staticmethod
    def list_products(db: Session):
        return repo.list_products(db)

    @staticmethod
    def get_product(
        product_id: int,
        db: Session,
    ):
        product = repo.get_product(db, product_id)

        if not product:
            raise AppError(
                404,
                "Product not found",
            )

        return product

    @staticmethod
    def search_products(
        name: str | None,
        category: str | None,
        db: Session,
    ):
        return repo.search_products(
            db,
            name,
            category,
        )


class CartService:
    @staticmethod
    def _view(
        item: model.CartItem,
    ) -> schema.CartItemView:
        unit_price = Decimal(str(item.product.price))
        line_total = unit_price * item.quantity

        return schema.CartItemView(
            cart_item_id=item.id,
            product_id=item.product_id,
            product_name=item.product.name,
            quantity=item.quantity,
            unit_price=unit_price,
            line_total=line_total,
        )

    @staticmethod
    def view(
        user_id: int,
        db: Session,
    ):
        if not repo.get_user(db, user_id):
            raise AppError(
                404,
                "User not found",
            )

        return [
            CartService._view(item)
            for item in repo.get_user_cart(db, user_id)
        ]

    @staticmethod
    def summary(
        user_id: int,
        db: Session,
    ):
        items = CartService.view(user_id, db)

        total = sum(
            (item.line_total for item in items),
            Decimal("0.00"),
        )

        return schema.CartSummary(
            user_id=user_id,
            items=items,
            total_amount=total,
        )

    @staticmethod
    def add(
        data: schema.CartAdd,
        db: Session,
    ):
        if not repo.get_user(db, data.user_id):
            raise AppError(
                404,
                "User not found",
            )

        product = repo.get_product(db, data.product_id)

        if not product:
            raise AppError(
                404,
                "Product not found",
            )

        existing = repo.get_cart_item_for_product(
            db,
            data.user_id,
            data.product_id,
        )

        requested_quantity = data.quantity

        if existing:
            requested_quantity += existing.quantity

        if requested_quantity > product.available_quantity:
            raise AppError(
                400,
                "Quantity exceeds available stock",
            )

        if existing:
            existing.quantity = requested_quantity
            item = existing
        else:
            item = model.CartItem(
                user_id=data.user_id,
                product_id=data.product_id,
                quantity=data.quantity,
            )
            db.add(item)

        try:
            db.commit()
            db.refresh(item)
            return CartService._view(item)

        except IntegrityError as exc:
            db.rollback()
            raise AppError(
                409,
                "Cart item could not be added",
            ) from exc

    @staticmethod
    def update(
        cart_item_id: int,
        data: schema.CartUpdate,
        db: Session,
    ):
        item = repo.get_cart_item(db, cart_item_id)

        if not item:
            raise AppError(
                404,
                "Cart item not found",
            )

        if data.quantity > item.product.available_quantity:
            raise AppError(
                400,
                "Quantity exceeds available stock",
            )

        item.quantity = data.quantity
        db.commit()
        db.refresh(item)

        return CartService._view(item)

    @staticmethod
    def remove(
        cart_item_id: int,
        db: Session,
    ):
        item = repo.get_cart_item(db, cart_item_id)

        if not item:
            raise AppError(
                404,
                "Cart item not found",
            )

        db.delete(item)
        db.commit()

        return "Cart item removed successfully"


class OrderService:
    @staticmethod
    def checkout(
        data: schema.CheckoutRequest,
        db: Session,
    ):
        if not repo.get_user(db, data.user_id):
            raise AppError(
                404,
                "User not found",
            )

        cart_items = repo.get_user_cart(db, data.user_id)

        if not cart_items:
            raise AppError(
                400,
                "Cannot checkout an empty cart",
            )

        total = Decimal("0.00")

        for item in cart_items:
            if item.quantity > item.product.available_quantity:
                raise AppError(
                    400,
                    f"Insufficient stock for {item.product.name}",
                )

            total += (
                Decimal(str(item.product.price))
                * item.quantity
            )

        order = model.Order(
            user_id=data.user_id,
            payment_method=data.payment_method,
            total_amount=total,
        )

        try:
            db.add(order)
            db.flush()

            for item in cart_items:
                current_price = Decimal(
                    str(item.product.price)
                )

                order.details.append(
                    model.OrderDetail(
                        product_id=item.product_id,
                        quantity=item.quantity,
                        price=current_price,
                    )
                )

                item.product.available_quantity -= (
                    item.quantity
                )

                db.delete(item)

            db.commit()
            db.refresh(order)

            return order

        except SQLAlchemyError as exc:
            db.rollback()
            raise AppError(
                500,
                "Checkout could not be completed",
            ) from exc

    @staticmethod
    def history(
        user_id: int,
        db: Session,
    ):
        if not repo.get_user(db, user_id):
            raise AppError(
                404,
                "User not found",
            )

        return repo.list_user_orders(db, user_id)

    @staticmethod
    def details(
        order_id: int,
        db: Session,
    ):
        order = repo.get_order(db, order_id)

        if not order:
            raise AppError(
                404,
                "Order not found",
            )

        return order