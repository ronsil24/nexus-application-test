import uuid
from enum import Enum
from datetime import datetime
from sqlalchemy import Column, String, Boolean, Numeric, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base
from sqlalchemy.ext.hybrid import hybrid_property

Base = declarative_base()

# Enums to restrict input data to specific allowed choices
class ProductType(str, Enum):
    COUPON = "COUPON"

class CouponValueType(str, Enum):
    STRING = "STRING"
    IMAGE = "IMAGE"

# =========================================================================
# 1. THE PARENT TABLE: Base Product Configuration
# Stores fields common to all types of items we might sell in the future.
# =========================================================================
class Product(Base):
    __tablename__ = "products"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    type = Column(SQLEnum(ProductType), nullable=False)
    image_url = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Tells the database: This table is a parent, and 'type' decides who the child is
    __mapper_args__ = {
        "polymorphic_on": type,
        "polymorphic_identity": ProductType.COUPON,
    }

# =========================================================================
# 2. THE CHILD TABLE: Coupon Configuration (Extends Product)
# Stores fields that only coupons use (pricing details and the secret code).
# =========================================================================
class Coupon(Product):
    __tablename__ = "coupons"

    # Foreign key directly connecting the coupon row to its parent row in products
    id = Column(UUID(as_uuid=True), ForeignKey("products.id"), primary_key=True)
    
    cost_price = Column(Numeric(10, 2), nullable=False)       
    margin_percentage = Column(Numeric(5, 2), nullable=False) 
    is_sold = Column(Boolean, default=False, nullable=False)   
    
    value_type = Column(SQLEnum(CouponValueType), nullable=False, default=CouponValueType.STRING)
    value = Column(String, nullable=False)  # The secret code (hidden until purchased!)

    __mapper_args__ = {
        "polymorphic_identity": ProductType.COUPON,
    }

    # SERVER-SIDE PRICE CALCULATOR: Automatically finds the minimum sell price
    # Formula: cost_price * (1 + margin_percentage / 100)
    # Calculated on the server to prevent external users from manipulating the price.
    @hybrid_property
    def minimum_sell_price(self) -> float:
        return float(self.cost_price * (1 + self.margin_percentage / 100))

    @hybrid_property
    def price(self) -> float:
        return self.minimum_sell_price
