from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from src.core.database import get_db
from src.core.exceptions import ProductNotFoundError
from src.models.product import Coupon
from src.schemas.product_schema import ProductDisplaySchema, PurchaseRequestSchema, PurchaseResponseSchema
from src.services.purchase_service import PurchaseService
from src.core.security import validate_bearer_token

# Defines the REST API routes for external integration (Reseller API)
router = APIRouter(prefix="/api/v1/products", tags=["Reseller API"], dependencies=[Depends(validate_bearer_token)])

# =========================================================================
# GET /api/v1/products - Fetch all unsold products
# =========================================================================
@router.get("", response_model=List[ProductDisplaySchema])
def get_available_products(db: Session = Depends(get_db)):
    # ProductDisplaySchema automatically masks sensitive database fields like 
    # cost_price, margin_percentage, and the secret code value from the response.
    return (
        db.query(Coupon)
        .filter(Coupon.is_sold.is_(False))
        .order_by(Coupon.created_at.desc())
        .all()
    )

# =========================================================================
# GET /api/v1/products/{productId} - Fetch single product by ID
# =========================================================================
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

# =========================================================================
# POST /api/v1/products/{productId}/purchase - Buy a product
# =========================================================================
@router.post("/{productId}/purchase", response_model=PurchaseResponseSchema)
def purchase_product(productId: UUID, payload: PurchaseRequestSchema, db: Session = Depends(get_db)):
    # Triggers the secure service layer to validate requirements and lock the database row
    coupon = PurchaseService.purchase_by_reseller(db, productId, payload.reseller_price)
    
    # Returns the exact JSON response format required by the API specification
    return PurchaseResponseSchema(
        product_id=coupon.id,
        final_price=payload.reseller_price,
        value_type=coupon.value_type.value,
        value=coupon.value
    )
