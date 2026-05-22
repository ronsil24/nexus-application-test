# src/schemas/product_schema.py

from pydantic import BaseModel, Field
from uuid import UUID
from src.models.product import CouponValueType

# =========================================================================
# 1. PUBLIC DISPLAY SCHEMA
# Used for public endpoints to hide sensitive database fields like cost_price, 
# margin_percentage, and the secret coupon value from unauthorized eyes.
# =========================================================================
class ProductDisplaySchema(BaseModel):
    id: UUID          
    name: str         
    description: str | None = None  
    image_url: str    
    price: float      # Automatically mapped to the minimum_sell_price hybrid property

    class Config:
        # Configures Pydantic to read data directly from SQLAlchemy database objects
        from_attributes = True


class AdminCouponResponseSchema(BaseModel):
    id: UUID
    name: str
    description: str | None = None
    image_url: str
    cost_price: float
    margin_percentage: float
    is_sold: bool
    value_type: CouponValueType
    value: str
    price: float

    class Config:
        from_attributes = True


# =========================================================================
# 2. PURCHASE REQUEST SCHEMA
# Defines the exact payload expected from a reseller during a purchase.
# =========================================================================
class PurchaseRequestSchema(BaseModel):
    reseller_price: float = Field(ge=0)


# =========================================================================
# 3. PURCHASE RESPONSE SCHEMA
# Defines the exact data structure returned after a successful purchase.
# This is the only schema that exposes the secret coupon value field.
# =========================================================================
class PurchaseResponseSchema(BaseModel):
    product_id: UUID    
    final_price: float  
    value_type: str     
    value: str          # The secret coupon code revealed only after payment

    class Config:
        from_attributes = True

# =========================================================================
# 4. ADMIN CREATE SCHEMA
# Defines the exact fields the admin must provide to create a new coupon.
# =========================================================================
class AdminCouponCreateSchema(BaseModel):
    name: str
    description: str | None = None
    image_url: str
    cost_price: float = Field(ge=0)
    margin_percentage: float = Field(ge=0)
    value_type: CouponValueType
    value: str       # The secret coupon code/barcode

# =========================================================================
# 5. ADMIN UPDATE SCHEMA
# Defines the fields the admin is allowed to update (all fields are optional).
# =========================================================================
class AdminCouponUpdateSchema(BaseModel):
    name: str | None = None
    description: str | None = None
    image_url: str | None = None
    cost_price: float | None = Field(default=None, ge=0)
    margin_percentage: float | None = Field(default=None, ge=0)
    value_type: CouponValueType | None = None
    value: str | None = None
