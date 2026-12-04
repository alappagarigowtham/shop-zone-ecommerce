# ShopZone – E-Commerce Platform

A full-stack learning project for an end-to-end DevOps pipeline.

## Stack
- Frontend: React + Vite
- Backend: Django + Django REST Framework
- Database: PostgreSQL
- Cache: Redis (health-checked service; application cache integration can be extended)
- Local development: Docker Compose
- Future delivery: GitHub Actions → Docker Hub → local Kubernetes

## Features
- Product catalogue, categories, search and product details
- Customer registration and token login
- Cart management
- Checkout and order history
- Simulated payment status (no real payment provider or real money)
- Admin interface for products, categories and orders

## Requirements
- Git
- Docker Engine + Docker Compose plugin, or Docker Desktop with a working Linux container backend
- A browser

> Office laptop note: Docker Desktop on Windows commonly requires WSL 2 or Hyper-V and may be blocked by company policy. If Docker is unavailable, ask IT for an approved environment or use an approved remote development environment. Do not bypass company controls.

## Start with Docker Compose
From this directory:

```bash
docker compose up --build
```

Then open:
- Storefront: http://localhost:5173
- API: http://localhost:8000/api/
- Django admin: http://localhost:8000/admin/

The first backend startup applies migrations and creates a demo admin account:
- Username: `admin`
- Password: `ShopZoneAdmin123!`

Change this password immediately if you expose the service beyond your local machine. This is a development-only credential.

## Seed demo catalogue
In another terminal:

```bash
docker compose exec backend python manage.py seed_demo
```

Demo customer:
- Email: `customer@shopzone.local`
- Password: `ShopZone123!`

## Run without Docker (optional)
You need Python 3.12+, Node.js 20+, and a reachable PostgreSQL database. Set `DATABASE_URL`, `SECRET_KEY`, and `DEBUG` in the backend environment. Then:

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 0.0.0.0:8000
```

In another terminal:

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0
```

For local non-container development, set `VITE_API_URL=http://localhost:8000/api` in `frontend/.env`.

## Main API routes
- `GET /api/products/` – list/search products (`?search=phone`)
- `GET /api/products/<id>/` – product details
- `GET /api/categories/` – categories
- `POST /api/register/` – register customer
- `POST /api/login/` – obtain DRF token
- `GET /api/cart/` – current user's cart (token required)
- `POST /api/cart/items/` – add `{ "product_id": 1, "quantity": 1 }`
- `PATCH /api/cart/items/<id>/` – update `{ "quantity": 2 }`
- `DELETE /api/cart/items/<id>/` – remove item
- `POST /api/checkout/` – create order from cart; accepts `{ "payment_method": "demo" }`
- `GET /api/orders/` – current user's orders

## Project layout
```text
shopzone/
├── backend/
│   ├── config/
│   ├── store/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
└── .gitignore
```

## Important scope and security notes
This is a substantial starter application, not a production-certified commerce platform. Before production, add real payment-provider integration with verified webhooks, email verification, password reset, rate limiting, audit logs, robust inventory reservation/concurrency handling, automated tests, observability, HTTPS, secret management, backups, and a security review. Never store card numbers or CVVs.
