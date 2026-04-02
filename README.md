# Finance Data Processing and Access Control Backend

## Project Title
Finance Dashboard Backend and Minimal Frontend (FastAPI)

## Description
This project is a complete backend system for a Finance Dashboard application, built with FastAPI and SQLite.

It demonstrates:
- API design and modular backend architecture
- Data modeling using SQLAlchemy ORM
- Input validation with Pydantic
- Role-based access control using FastAPI dependencies
- Dashboard analytics APIs for aggregated finance insights
- A simple frontend built with HTML, CSS, and vanilla JavaScript using mock role selection

The implementation is intentionally clean and practical for internship-assignment evaluation.

## Tech Stack
- Backend framework: FastAPI
- Database: SQLite
- ORM: SQLAlchemy
- Validation: Pydantic
- Frontend: HTML, CSS, Vanilla JavaScript
- ASGI server: Uvicorn

## Features Implemented

### 1. User and Role Management
- User model fields:
  - `id`
  - `name`
  - `email` (unique)
  - `role` (`Viewer`, `Analyst`, `Admin`)
  - `is_active`
- Full CRUD APIs for users
- User management APIs are restricted to `Admin`

### 2. Financial Records Management
- Financial record model fields:
  - `id`
  - `amount`
  - `type` (`income` / `expense`)
  - `category`
  - `date`
  - `description`
- CRUD APIs for records:
  - `POST /records`
  - `GET /records`
  - `PUT /records/{id}`
  - `DELETE /records/{id}`
- Filtering support on list endpoint:
  - `type`
  - `category`
  - `date`

### 3. Dashboard Summary APIs
- `GET /dashboard/summary`
  - `total_income`
  - `total_expense`
  - `net_balance`
- `GET /dashboard/category-summary`
- `GET /dashboard/recent` (last 5 records)
- `GET /dashboard/monthly-summary`

### 4. Role-Based Access Control (Dependency Injection)
The system uses `X-User-Role` header to simulate authentication and enforce permissions.

- `Viewer`: can only access dashboard insight endpoints (`/dashboard/*`)
- `Analyst`: can view records and dashboard insights, but cannot create/update/delete
- `Admin`: full access (create/update/delete records + full user management)

### 5. Validation and Error Handling
- Pydantic schema validation for request/response models
- Proper HTTP status codes (`400`, `401`, `403`, `404`, `409`, `422`)
- Clear error messages for invalid role/header, duplicate users, missing resources, and invalid payloads

### 6. Minimal Frontend
- Dashboard page:
  - Total income, expenses, net balance
  - Recent transactions list
- Records page:
  - Add transaction form (visible for Admin)
  - Records table
  - Filters by type and category
- Role simulation dropdown:
  - `Viewer`, `Analyst`, `Admin`
  - Selected role is sent to backend via `X-User-Role`
- Theme toggle:
  - Light/Dark mode toggle button with localStorage persistence

## Project Structure

```text
.
├── main.py
├── database.py
├── models.py
├── schemas.py
├── dependencies.py
├── requirements.txt
├── README.md
├── routes/
│   ├── __init__.py
│   ├── users.py
│   ├── records.py
│   └── dashboard.py
└── static/
    ├── dashboard.html
    ├── records.html
    ├── styles.css
    └── app.js
```

## Setup Instructions

### 1. Clone or open project
Open this folder in your terminal/editor.

### 2. Create virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Run backend server

```powershell
uvicorn main:app --reload
```

### 5. Open app in browser
- UI: `http://127.0.0.1:8000/`
- Swagger docs: `http://127.0.0.1:8000/docs`

## How to Run Backend and Frontend
- The backend and frontend run from the same FastAPI server.
- Frontend static files are served from `/static`.
- Root path `/` opens the dashboard page.

## API Endpoint List with Examples

All endpoints require header:

```http
X-User-Role: Viewer | Analyst | Admin
```

### Health
- `GET /health`

### Users (Admin only)
- `POST /users`

```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "role": "Analyst",
  "is_active": true
}
```

- `GET /users`
- `GET /users/{user_id}`
- `PUT /users/{user_id}`

```json
{
  "role": "Viewer",
  "is_active": false
}
```

- `DELETE /users/{user_id}`

### Records
- `POST /records` (Admin only)

```json
{
  "amount": 1500,
  "type": "income",
  "category": "Salary",
  "date": "2026-04-01",
  "description": "Monthly salary"
}
```

- `GET /records` (Analyst, Admin)
- `GET /records?type=expense`
- `GET /records?category=Food`
- `GET /records?date=2026-04-01`
- `PUT /records/{id}` (Admin only)
- `DELETE /records/{id}` (Admin only)

### Dashboard
- `GET /dashboard/summary`
- `GET /dashboard/category-summary`
- `GET /dashboard/recent`
- `GET /dashboard/monthly-summary`

## Assumptions Made
- Mock authentication is implemented via request header `X-User-Role`.
- `Viewer` can only access dashboard insights, while `Analyst` can access records and insights in read-only mode.
- Actual token/session authentication is out of scope for this assignment.
- SQLite is used for local simplicity and quick setup.
- No pagination is included to keep implementation focused on core requirements.

## Future Improvements
- Add JWT-based authentication and real user login
- Enforce `is_active` checks in auth flow
- Add pagination and search for records
- Add unit/integration tests
- Add soft delete and audit trails
- Add charts in frontend (category/monthly trends)
- Add Docker support and deployment instructions
