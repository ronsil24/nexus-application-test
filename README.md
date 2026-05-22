# Nexus Digital Coupon Marketplace

Backend exercise implementation for a coupon marketplace with:

- Admin CRUD for coupon inventory
- Direct-customer purchase flow
- Bearer-protected reseller REST API
- PostgreSQL persistence
- Dockerized runtime
- Minimal frontend served by the FastAPI app

## Tech Stack

- FastAPI
- SQLAlchemy
- PostgreSQL
- Vanilla HTML/CSS/JavaScript
- Docker Compose

## Project Structure

```text
Nexus-Marketplace/
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── src/
│   ├── api/
│   │   ├── admin.py
│   │   ├── public.py
│   │   └── reseller.py
│   ├── core/
│   │   ├── database.py
│   │   ├── exceptions.py
│   │   └── security.py
│   ├── models/
│   │   └── product.py
│   ├── schemas/
│   │   └── product_schema.py
│   ├── services/
│   │   └── purchase_service.py
│   └── main.py
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Features

### Domain Model

- `Product` is the base entity with UUID, name, description, type, image URL, and timestamps.
- `Coupon` extends `Product` using SQLAlchemy joined-table inheritance.
- `minimum_sell_price` is derived server-side from `cost_price` and `margin_percentage`.

### Business Rules

- `cost_price >= 0`
- `margin_percentage >= 0`
- `reseller_price >= minimum_sell_price`
- coupon value is hidden from public listing endpoints
- coupon value is only returned after successful purchase
- purchase operations lock the row with `SELECT FOR UPDATE` to avoid double-selling

### APIs

- Public frontend API:
  - `GET /api/products`
  - `GET /api/products/{productId}`
  - `POST /api/products/{productId}/purchase`
- Reseller API:
  - `GET /api/v1/products`
  - `GET /api/v1/products/{productId}`
  - `POST /api/v1/products/{productId}/purchase`
- Admin API:
  - `POST /api/admin/products`
  - `GET /api/admin/products`
  - `PUT /api/admin/products/{productId}`
  - `DELETE /api/admin/products/{productId}`

### Frontend

- `GET /app` serves the minimal frontend
- Admin mode lets you create and view coupons
- Customer mode lets you view available coupons and purchase them

### Admin UI vs Admin API

- The exercise requires full admin CRUD in the backend API: create, view, update, and delete.
- The frontend is intentionally minimal per the exercise requirements, so the Admin UI only exposes create and view actions.
- Update and delete are still supported through the Admin REST API endpoints and can be tested via Swagger UI at `http://localhost:8000/docs`, Postman, or `curl`.

## Setup

### 1. Create your environment file

Copy `.env.example` to `.env` and fill in your own local values.

Required variables:

- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_DB`
- `RESELLER_API_TOKEN`

### 2. Start the app with Docker

```bash
docker compose up --build
```

### 3. Open the app

- Frontend: `http://localhost:8000/app`
- API docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/`

## Example Reseller Requests

Use your own token from `.env`.

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/v1/products
```

```bash
curl -X POST \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"reseller_price": 120.00}' \
  http://localhost:8000/api/v1/products/<PRODUCT_ID>/purchase
```

## Notes

- The project uses PostgreSQL row locking through SQLAlchemy to make purchases atomic.
- The frontend is intentionally minimal because the exercise focuses on backend design and business rules.
- Secrets are read from environment variables and should not be committed.
