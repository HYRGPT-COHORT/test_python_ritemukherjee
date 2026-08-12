from sqlalchemy.orm import Session

import model


def get_user(db: Session, user_id: int):
    return (
        db.query(model.User)
        .filter(model.User.id == user_id)
        .first()
    )


def get_user_by_email(db: Session, email: str):
    return (
        db.query(model.User)
        .filter(model.User.email == email)
        .first()
    )


def get_category(db: Session, category_id: int):
    return (
        db.query(model.Category)
        .filter(model.Category.id == category_id)
        .first()
    )


def get_category_by_name(db: Session, name: str):
    return (
        db.query(model.Category)
        .filter(model.Category.name == name)
        .first()
    )


def list_categories(db: Session):
    return (
        db.query(model.Category)
        .order_by(model.Category.name)
        .all()
    )


def get_product(db: Session, product_id: int):
    return (
        db.query(model.Product)
        .filter(model.Product.id == product_id)
        .first()
    )


def get_product_by_name(db: Session, name: str):
    return (
        db.query(model.Product)
        .filter(model.Product.name == name)
        .first()
    )


def list_products(db: Session):
    return (
        db.query(model.Product)
        .order_by(model.Product.name)
        .all()
    )


def search_products(
    db: Session,
    name: str | None,
    category: str | None,
):
    query = db.query(model.Product)

    if name:
        query = query.filter(
            model.Product.name.ilike(f"%{name}%")
        )

    if category:
        query = query.join(model.Category).filter(
            model.Category.name.ilike(f"%{category}%")
        )

    return (
        query.order_by(model.Product.name)
        .all()
    )


def get_cart_item(db: Session, cart_item_id: int):
    return (
        db.query(model.CartItem)
        .filter(model.CartItem.id == cart_item_id)
        .first()
    )


def get_user_cart(db: Session, user_id: int):
    return (
        db.query(model.CartItem)
        .filter(model.CartItem.user_id == user_id)
        .order_by(model.CartItem.id)
        .all()
    )


def get_cart_item_for_product(
    db: Session,
    user_id: int,
    product_id: int,
):
    return (
        db.query(model.CartItem)
        .filter(
            model.CartItem.user_id == user_id,
            model.CartItem.product_id == product_id,
        )
        .first()
    )


def list_user_orders(db: Session, user_id: int):
    return (
        db.query(model.Order)
        .filter(model.Order.user_id == user_id)
        .order_by(model.Order.order_date.desc())
        .all()
    )


def get_order(db: Session, order_id: int):
    return (
        db.query(model.Order)
        .filter(model.Order.id == order_id)
        .first()
    )