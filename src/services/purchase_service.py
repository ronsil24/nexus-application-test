from sqlalchemy.orm import Session
from src.models.product import Coupon
from src.core.exceptions import ProductNotFoundError, ProductAlreadySoldError, PriceTooLowError

class PurchaseService:
    
    @staticmethod
    def purchase_by_reseller(db: Session, product_id, reseller_price: float) -> Coupon:
        """
        Executes a secure coupon purchase workflow for an external reseller.
        """
        # .with_for_update() locks this specific row in the database.
        # This prevents race conditions: if two requests try to buy the same coupon 
        # at the exact same millisecond, only the first request succeeds, and the second waits.
        coupon = db.query(Coupon).filter(Coupon.id == product_id).with_for_update().first()
        
        # VALIDATION 1: Check if the product exists in the database
        if not coupon:
            raise ProductNotFoundError()
            
        # VALIDATION 2: Check if the product was already sold to someone else
        if coupon.is_sold:
            raise ProductAlreadySoldError()
            
        # VALIDATION 3: Check if the reseller's price is high enough
        if reseller_price < coupon.minimum_sell_price:
            raise PriceTooLowError()
            
        # STATE MUTATION: Mark the coupon as sold
        coupon.is_sold = True
        
        # Save changes to the database and release the row lock
        db.commit()
        db.refresh(coupon)
        
        return coupon # Returns the coupon, which now includes the secret value field

    @staticmethod
    def purchase_direct(db: Session, product_id) -> Coupon:
        """
        Executes a secure purchase workflow for a direct customer via the website.
        """
        # Lock the row to prevent collisions between different buying channels
        coupon = db.query(Coupon).filter(Coupon.id == product_id).with_for_update().first()
        
        if not coupon:
            raise ProductNotFoundError()
            
        if coupon.is_sold:
            raise ProductAlreadySoldError()
            
        # Direct website customers always pay the listed price, so no price check is needed
        coupon.is_sold = True
        
        db.commit()
        db.refresh(coupon)
        return coupon
