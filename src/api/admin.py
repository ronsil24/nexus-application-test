# src/api/admin.py

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from src.core.database import get_db
from src.core.exceptions import ProductNotFoundError
from src.models.product import Coupon, ProductType
from src.schemas.product_schema import (
    AdminCouponCreateSchema,
    AdminCouponResponseSchema,
    AdminCouponUpdateSchema,
)

# Admin routes for managing the marketplace storage
router = APIRouter(prefix="/api/admin/products", tags=["Admin API"])

# =========================================================================
# 1. CREATE - POST /api/admin/products (Create a new coupon)
# =========================================================================
@router.post("", response_model=AdminCouponResponseSchema, status_code=status.HTTP_201_CREATED)
def create_coupon(payload: AdminCouponCreateSchema, db: Session = Depends(get_db)):
    """Allows the admin to create a new coupon in the system"""
    coupon = Coupon(
        name=payload.name,
        description=payload.description,
        image_url=payload.image_url,
        type=ProductType.COUPON,
        cost_price=payload.cost_price,
        margin_percentage=payload.margin_percentage,
        value_type=payload.value_type,
        value=payload.value,
    )
    db.add(coupon)
    db.commit()
    db.refresh(coupon)
    return coupon

# =========================================================================
# 2. READ - GET /api/admin/products (View all coupons - sold & unsold)
# =========================================================================
@router.get("", response_model=List[AdminCouponResponseSchema])
def get_all_coupons_for_admin(db: Session = Depends(get_db)):
    """Allows the admin to see ALL coupons, including secret values and cost prices"""
    return db.query(Coupon).order_by(Coupon.created_at.desc()).all()

# =========================================================================
# 3. UPDATE - PUT /api/admin/products/{productId} (Update an existing coupon)
# =========================================================================
@router.put("/{productId}", response_model=AdminCouponResponseSchema)
def update_coupon(productId: UUID, payload: AdminCouponUpdateSchema, db: Session = Depends(get_db)):
    """Allows the admin to update any field of an existing coupon"""
    coupon = db.query(Coupon).filter(Coupon.id == productId).first()
    if not coupon:
        raise ProductNotFoundError()

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(coupon, field, value)

    db.commit()
    db.refresh(coupon)
    return coupon

# =========================================================================
# 4. DELETE - DELETE /api/admin/products/{productId} (Delete a coupon)
# =========================================================================
@router.delete("/{productId}", status_code=status.HTTP_204_NO_CONTENT)
def delete_coupon(productId: UUID, db: Session = Depends(get_db)):
    """Allows the admin to delete a coupon from the system"""
    coupon = db.query(Coupon).filter(Coupon.id == productId).first()
    if not coupon:
        raise ProductNotFoundError()

    db.delete(coupon)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
