# src/core/exceptions.py

# =========================================================================
# APPLICATION CORE EXCEPTIONS
# Centralized domain errors to ensure consistent error formats and status codes.
# =========================================================================

class CouponMarketplaceException(Exception):
    """Base exception class for all domain-specific system errors"""
    def __init__(self, error_code: str, message: str, status_code: int):
        self.error_code = error_code   # The error identifier required by the assignment spec
        self.message = message         # Human-readable error message
        self.status_code = status_code # Standard HTTP status code
        super().__init__(self.message)

# ERROR 1: Triggered when a requested product ID does not exist (HTTP 404)
class ProductNotFoundError(CouponMarketplaceException):
    def __init__(self):
        super().__init__("PRODUCT_NOT_FOUND", "The requested product was not found.", 404)

# ERROR 2: Triggered when a product is already flagged as sold in the database (HTTP 409)
class ProductAlreadySoldError(CouponMarketplaceException):
    def __init__(self):
        super().__init__("PRODUCT_ALREADY_SOLD", "This product has already been purchased.", 409)

# ERROR 3: Triggered when a reseller sends a price below the minimum threshold (HTTP 400)
class PriceTooLowError(CouponMarketplaceException):
    def __init__(self):
        super().__init__("RESELLER_PRICE_TOO_LOW", "The provided reseller price is below the minimum allowed sell price.", 400)


class UnauthorizedError(CouponMarketplaceException):
    def __init__(self):
        super().__init__("UNAUTHORIZED", "Missing or invalid authentication token.", 401)
