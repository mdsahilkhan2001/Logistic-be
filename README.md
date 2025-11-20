# Logistic Backend (Django + DRF)

This Django backend powers the `logisitic--fe` frontend. It exposes JWT auth and REST endpoints under `/api` matching the frontend calls.

## Endpoints (selected)
- Auth: `POST /api/login/`, `POST /api/register/`, `POST /api/token/refresh/`, `GET/PATCH /api/users/me/`, `GET /api/users/`
- Leads: `GET/POST /api/leads/`, `GET/PATCH/DELETE /api/leads/{id}/`, `POST /api/leads/{id}/costing/`, `POST /api/leads/{id}/generate-pi/`
- Orders: `GET/POST /api/orders/`, `GET /api/orders/{id}/`, `GET /api/orders/designer/`, `GET /api/orders/my/`, `POST /api/orders/{id}/upload-design/`, `PATCH /api/orders/{id}/production/`, `POST /api/orders/{id}/qc/`, `POST /api/orders/{id}/shipment/`
- Documents: `GET /api/documents/`, `GET /api/documents/order/{orderId}/`, `GET /api/documents/{type}/{id}/download/`
- WhatsApp (mock): `POST /api/whatsapp/send/`, `POST /api/whatsapp/send-document/`, `GET /api/whatsapp/history/{orderId}/`

## Quickstart (Windows)

1) Install dependencies
```powershell
C:/Users/geriv/AppData/Local/Programs/Python/Python312/python.exe -m pip install -r logistic--be/requirements.txt
```

2) Create env file (optional; defaults good for dev)
```powershell
Copy-Item logistic--be/.env.example logistic--be/.env
```

3) Migrate and run
```powershell
cd logistic--be
C:/Users/geriv/AppData/Local/Programs/Python/Python312/python.exe manage.py migrate
C:/Users/geriv/AppData/Local/Programs/Python/Python312/python.exe manage.py runserver 0.0.0.0:8000
```

The frontend (running on port 3000) expects `VITE_API_BASE_URL` to be `http://localhost:8000/api`.

## API Docs
- OpenAPI schema: `http://localhost:8000/api/schema/`
- Swagger UI: `http://localhost:8000/api/docs/`

## Notes
- CORS allows `http://localhost:3000` by default. Adjust via `.env`.
- Authentication is JWT (Bearer). Frontend refresh flow uses `/api/token/refresh/`.
- Demo users are seeded via migration `accounts.0002_demo_users` with password `password` for usernames `admin`, `buyer`, `salesman`, and `designer`.