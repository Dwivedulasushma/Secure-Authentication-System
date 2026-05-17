# Secure Authentication System

A production-ready Flask authentication API using JWT and bcrypt.

## Tech Stack
- **Python** – Flask, PyJWT, bcrypt
- **Database** – PostgreSQL (via SQLAlchemy + Flask-Migrate)
- **Security** – bcrypt password hashing, JWT access tokens, rotating refresh tokens, rate limiting

---

## Project Structure

```
secure_auth/
├── app/
│   ├── __init__.py          # Application factory
│   ├── extensions.py        # db, migrate, limiter
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py          # User model with bcrypt
│   │   └── refresh_token.py # Session/refresh token model
│   ├── routes/
│   │   ├── __init__.py
│   │   └── auth.py          # Register, login, refresh, logout, /me
│   └── utils/
│       ├── __init__.py
│       ├── decorators.py    # @login_required
│       ├── jwt_utils.py     # Token generation & decoding
│       └── validators.py    # Input validation
├── config/
│   ├── __init__.py
│   └── settings.py          # Dev / Prod / Test configs
├── migrations/              # Flask-Migrate auto-generated
├── tests/
│   ├── __init__.py
│   └── test_auth.py         # Pytest test suite
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
└── run.py                   # Entrypoint
```

---

## Setup

```bash
# 1. Clone and create virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your DATABASE_URL and secret keys

# 4. Initialize the database
flask db init
flask db migrate -m "initial schema"
flask db upgrade

# 5. Run the server
python run.py
```

---

## API Endpoints

| Method | Endpoint              | Auth Required | Description                      |
|--------|-----------------------|---------------|----------------------------------|
| POST   | `/api/auth/register`  | No            | Create a new user account        |
| POST   | `/api/auth/login`     | No            | Login; returns access + refresh  |
| POST   | `/api/auth/refresh`   | No            | Rotate refresh token             |
| POST   | `/api/auth/logout`    | Yes           | Revoke a single refresh token    |
| POST   | `/api/auth/logout-all`| Yes           | Revoke all active sessions       |
| GET    | `/api/auth/me`        | Yes           | Get current user profile         |

### Example: Register
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"Secure123"}'
```

### Example: Protected Request
```bash
curl http://localhost:5000/api/auth/me \
  -H "Authorization: Bearer <access_token>"
```

---

## Running Tests

```bash
pytest -v
```

---

## Security Features
- **bcrypt** with cost factor 12 for password hashing
- **Short-lived JWT** access tokens (15 min default)
- **Rotating refresh tokens** — old token is revoked on each refresh
- **Rate limiting** — 10 requests/minute on auth endpoints
- **Input validation** — username, email, and password strength checks
- **Logout-all** — instantly revoke all user sessions
