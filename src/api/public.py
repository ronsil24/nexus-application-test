from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from src.core.database import get_db
from src.core.exceptions import ProductNotFoundError
from src.models.product import Coupon
from src.schemas.product_schema import ProductDisplaySchema, PurchaseResponseSchema
from src.services.purchase_service import PurchaseService

router = APIRouter(prefix="/api/products", tags=["Public API"])


@router.get("", response_model=List[ProductDisplaySchema])
def get_available_products(db: Session = Depends(get_db)):
    return (
        db.query(Coupon)
        .filter(Coupon.is_sold.is_(False))
        .order_by(Coupon.created_at.desc())
        .all()
    )


@router.get("/{productId}", response_model=ProductDisplaySchema)
def get_product_by_id(productId: UUID, db: Session = Depends(get_db)):
    coupon = (
        db.query(Coupon)
        .filter(Coupon.id == productId, Coupon.is_sold.is_(False))
        .first()
    )
    if not coupon:
        raise ProductNotFoundError()
    return coupon


@router.post("/{productId}/purchase", response_model=PurchaseResponseSchema)
def purchase_product(productId: UUID, db: Session = Depends(get_db)):
    coupon = PurchaseService.purchase_direct(db, productId)
    return PurchaseResponseSchema(
        product_id=coupon.id,
        final_price=coupon.minimum_sell_price,
        value_type=coupon.value_type.value,
        value=coupon.value,
    )
