# src/main.py
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.core.database import engine
from src.models.product import Base
from src.core.exceptions import CouponMarketplaceException
from src.api.public import router as public_router
from src.api.reseller import router as reseller_router
from src.api.admin import router as admin_router

# Tell SQLAlchemy to automatically create all our tables if they don't exist yet
Base.metadata.create_all(bind=engine)

# Initialize the main FastAPI application
app = FastAPI(title="Nexus Digital Coupon Marketplace", version="1.0.0")
frontend_dir = Path(__file__).resolve().parent.parent / "frontend"

# Enable CORS (Cross-Origin Resource Sharing) so our frontend file can talk to the backend smoothly
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this. For the exercise, "*" allows all.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================================================================
# GLOBAL ERROR INTERCEPTOR (Exception Handler)
# Captures our custom domain errors and shapes them into the required assignment format:
# { "error_code": "ERROR_NAME", "message": "Human readable text" }
# =========================================================================
@app.exception_handler(CouponMarketplaceException)
def coupon_marketplace_exception_handler(request: Request, exc: CouponMarketplaceException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error_code": exc.error_code,
            "message": exc.message
        }
    )

# Register the API routers to the main server app
app.include_router(public_router)
app.include_router(reseller_router)
app.include_router(admin_router)
app.mount("/ui", StaticFiles(directory=frontend_dir), name="frontend")

# Basic status root endpoint to verify the server is running smoothly
@app.get("/")
def read_root():
    return {"status": "healthy", "service": "coupon-marketplace-api"}


@app.get("/app", include_in_schema=False)
def serve_frontend():
    return RedirectResponse(url="/ui/index.html")
