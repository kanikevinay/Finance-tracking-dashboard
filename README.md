# Finance Tracking Dashboard

🚀 Live Demo: https://finance-tracking-dashboard.onrender.com  
📄 API Docs: https://finance-tracking-dashboard.onrender.com/docs

Note: This project uses SQLite and is deployed on Render free tier, so data resets after inactivity.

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

## Validation Rules and Error Handling

### Input Validation
All API inputs are validated using Pydantic with the following rules:

#### User Fields
- `name`: 2-100 characters (required)
- `email`: Valid email format, unique across users (required)
- `role`: One of `Viewer`, `Analyst`, `Admin` (defaults to Viewer)
- `is_active`: Boolean (defaults to True)

#### Record Fields
- `amount`: Positive float greater than 0 (required)
- `type`: One of `income` or `expense` (required)
- `category`: 2-100 characters (required)
- `date`: ISO format `YYYY-MM-DD` (required)
- `description`: Max 500 characters, optional

### HTTP Status Codes and Errors

| Code | Scenario | Example |
|------|----------|---------|
| `200` | Successful GET request | Listing records, dashboard summary |
| `201` | Successful POST (creation) | User or record created |
| `204` | Successful DELETE | Record deleted (no content returned) |
| `400` | Bad Request | Malformed JSON, invalid enum values |
| `401` | Missing/Invalid role header | `X-User-Role` header missing or invalid value |
| `403` | Forbidden (insufficient permissions) | Viewer trying to create a record, Analyst trying to delete |
| `404` | Resource not found | User ID 999 doesn't exist |
| `409` | Conflict (duplicate key) | Email already registered |
| `422` | Validation error | Invalid date format, negative amount, email format error |

### Common Validation Failures

#### Invalid Date Format
```json
Request: {"amount": 100, "type": "income", "category": "Salary", "date": "04/01/2026"}
Response (422): {
  "detail": [{
    "type": "value_error",
    "loc": ["body", "date"],
    "msg": "Value error, Invalid date format. Use ISO format YYYY-MM-DD."
  }]
}
```

#### Negative Amount
```json
Request: {"amount": -100, "type": "income", "category": "Salary", "date": "2026-04-01"}
Response (422): {
  "detail": [{
    "type": "greater_than",
    "loc": ["body", "amount"],
    "msg": "Input should be greater than 0"
  }]
}
```

#### Duplicate Email
```json
Request: {"name": "User 2", "email": "existing@example.com"}
Response (409): {
  "detail": "A user with this email already exists."
}
```

#### Missing Role Header
```
Request: GET /records (no X-User-Role header)
Response (401): {
  "detail": "Missing X-User-Role header. Allowed values: Viewer, Analyst, Admin."
}
```

#### Access Control Violation
```
Request: DELETE /records/1 with X-User-Role: Viewer
Response (403): {
  "detail": "You do not have permission to perform this action."
}
```

## Troubleshooting

### Server won't start: PowerShell syntax error
**Problem**: `Unexpected token '-m' in expression or statement`

**Solution**: Use the call operator `&` to invoke the Python executable:
```powershell
& ".\.venv\Scripts\python.exe" -m uvicorn main:app --reload
```

### Server won't start: Module not found error
**Problem**: `ModuleNotFoundError: No module named 'fastapi'`

**Solution**: Ensure virtual environment is activated and dependencies are installed:
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Frontend shows "Not authorized" or "403"
**Problem**: API returns 403 Forbidden on dashboard or records pages

**Solution**: Check the role dropdown selector in the UI. Ensure:
- Viewer: Can only see dashboard (Records page is blocked)
- Analyst: Can see Records and Dashboard, but cannot add/edit/delete
- Admin: Full access to all features

### Date mismatch in UI vs database
**Problem**: Date appears swapped (e.g., "April 1" shows as "January 4")

**Solution**: 
- Frontend uses `new Date(dateValue).toLocaleDateString()` to format dates based on browser locale
- Backend stores dates as ISO format `YYYY-MM-DD` in SQLite
- Both are correct; the display adapts to your system locale

### Empty dashboard with no records
**Problem**: Dashboard shows "No records found" even though records are in database

**Solution**:
- Ensure you're logged in as Admin or Analyst to see records
- Use the Records page to add transactions as Admin
- Check that records have `date` values within the current time range

## Design Decisions and Architecture

### Role-Based Access Control (RBAC)
- Implemented using FastAPI dependency injection (`require_roles` decorator)
- Roles passed via `X-User-Role` header for simplicity and testability
- No actual authentication token system (out of scope for this assignment)
- Clear separation: permission checks happen at route level, before handlers execute

### Database Schema
- **Users table**: Stores user info with role and active status
- **FinancialRecords table**: Stores transactions with typed amounts and categorized entries
- Indexes on `category`, `date`, `type` for efficient filtering
- Unique constraint on email to prevent duplicates

### Frontend Design
- No frameworks (pure HTML/CSS/JavaScript) for clarity and minimal dependencies
- Role selector stored in `localStorage` for persistence across page loads
- Theme toggle (light/dark) also persisted via `localStorage`
- Fetch API with `X-User-Role` header to match backend expectations

### Validation Strategy
- **Frontend**: Client-side validation for UX (type, required fields)
- **Backend**: Strict Pydantic validation with descriptive error messages
- **Date handling**: HTML `input[type="date"]` returns ISO format; no manual parsing
- **Filters**: Case-insensitive category matching, exact date matching for precision

## Code Quality and Maintainability

### Docstrings
All route handlers include comprehensive docstrings explaining:
- What the endpoint does
- Required parameters and their types
- Return values and structure
- Possible error codes and reasons

Example:
```python
def create_record(payload: schemas.RecordCreate, db: Session = Depends(get_db)):
    """
    Create a new financial record (Admin only).
    
    Args:
        payload: Record data (amount, type, category, date, description).
        db: Database session.
    
    Returns:
        Created record with assigned ID.
    
    Raises:
        422: Validation error (invalid amount, date format, etc.).
        403: Insufficient permissions.
    """
```

### Code Organization
- **models.py**: SQLAlchemy ORM definitions for User and FinancialRecord
- **schemas.py**: Pydantic schemas for validation and serialization
- **dependencies.py**: Reusable RBAC logic and database session management
- **routes/**: Modular route handlers separated by domain (users, records, dashboard)
- **static/**: Frontend code isolated from backend logic

## Assumptions Made
- Mock authentication is implemented via request header `X-User-Role`.
- `Viewer` can only access dashboard insights, while `Analyst` can access records and insights in read-only mode.
- Actual token/session authentication is out of scope for this assignment.
- SQLite is used for local simplicity and quick setup.
- No pagination is included to keep implementation focused on core requirements.
- Database is auto-initialized on first run using SQLAlchemy metadata.
- CORS is permissive (allow_origins=["*"]) for development; restrict in production.

## Future Improvements
- Add JWT-based authentication and real user login
- Enforce `is_active` checks in auth flow
- Add pagination and search for records (with cursor-based pagination)
- Add unit/integration tests (pytest with TestClient)
- Add soft delete functionality and audit trails (created_at, updated_at, deleted_at)
- Add charts in frontend (category/monthly trends using Chart.js)
- Add Docker support and deployment instructions (Dockerfile, docker-compose.yml)
- Add rate limiting to prevent abuse
- Add request logging and structured logging for debugging
- Add export functionality (CSV/PDF for records)
- Add data validation at schema level with min/max constraints for amounts
