# Income-Expense API

An income-expense management system with JWT authentication, built with Django Rest Framework. Using Celery and Redis, PDF reports are generated in the background and automatically sent to the user's Telegram bot.

## Technologies

- Python 3.12
- Django + Django REST Framework
- SimpleJWT (authentication)
- Celery + Redis (background tasks)
- Aiogram 3.12 (sending reports via Telegram bot)
- SQLite (development) / PostgreSQL (production, Docker)
- Matplotlib + ReportLab (PDF reports and charts)
- drf-spectacular (Swagger)
[README.md](README.md)
---

## Installation steps (local, without Docker)

### 1. Clone the repo
```bash
git clone <github_link>
cd imtixon_DRF
```

### 2. Virtual environment
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install the libraries
```bash
pip install -r requirements.txt
```

### 4. Create a .env file
```
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
EMAIL_HOST_USER=email@gmail.com
EMAIL_HOST_PASSWORD=app-password
OTP_EXPIRY_MINUTES=2

CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0
```

### 5. Migrations
```bash
python manage.py migrate
```

### 6. Create a superuser
```bash
python manage.py createsuperuser
```

### 7. Start Redis
Redis must be installed on the local machine or started via Docker:
```bash
docker run -d -p 6379:6379 redis:alpine
```

### 8. Start the server
```bash
python manage.py runserver
```

### 9. Start the Celery worker (in a separate terminal)
```bash
celery -A config worker -l info
```

### 10. Swagger
```
http://127.0.0.1:8000/api/docs/
```

---

## Multi-step Registration

```
Step 1: Email + password are entered
Step 2: An OTP code is sent to the email and verified
Step 3: First name, last name and username are filled in
```

---

## API Endpoints

### Users

| URL | Method | Description | Token |
|-----|--------|--------|-------|
| `/user/signup/` | POST | Sign up (email + password) | No |
| `/user/code-verify/` | POST | Verify OTP code | No |
| `/user/update-info/` | PUT | Complete profile (first name, last name) | Yes (VERIFY) |
| `/user/edit-profile/` | PUT | Edit profile | Yes (DONE) |
| `/user/login/` | POST | Login (email or username) | No |
| `/user/logout/` | POST | Logout (refresh token blacklist) | Yes |

### Signup - Step 1
```json
POST /user/signup/
{
    "email": "user@gmail.com",
    "password": "Parol123"
}
```
Response:
```json
{
    "message": "Emailga kod yuborildi",
    "user_id": "uuid"
}
```

### Signup - Step 2
```json
POST /user/code-verify/
{
    "user_id": "uuid",
    "code": "Abc123"
}
```
Response:
```json
{
    "message": "Tasdiqlandi",
    "token": {
        "access": "...",
        "refresh": "..."
    }
}
```

### Signup - Step 3
```json
PUT /user/update-info/
Authorization: Bearer <access_token>
{
    "first_name": "Ali",
    "last_name": "Valiyev",
    "username": "ali_v"
}
```

### Login
```json
POST /user/login/
{
    "login": "user@gmail.com",   // email or username
    "password": "Parol123"
}
```
Response:
```json
{
    "message": "Xush kelibsiz",
    "token": {
        "access": "...",
        "refresh": "..."
    }
}
```

### Logout
```json
POST /user/logout/
Authorization: Bearer <access_token>
{
    "refresh": "refresh_token"
}
```

### Edit profile
```json
PUT /user/edit-profile/
Authorization: Bearer <access_token>
{
    "first_name": "Ali",
    "last_name": "Valiyev",
    "username": "ali_v",
    "email": "newemail@gmail.com",
    "old_password": "EskiParol1",
    "new_password": "YangiParol1",
    "confirm_password": "YangiParol1"
}
```

---

### Categories

| URL | Method | Description | Token |
|-----|--------|--------|-------|
| `/transaction/categories/` | GET | All categories | Yes |
| `/transaction/categories/` | POST | Create category | Yes |
| `/transaction/categories/{id}/` | GET | Category detail | Yes |
| `/transaction/categories/{id}/` | PUT | Update category | Yes |
| `/transaction/categories/{id}/` | DELETE | Delete category | Yes |

```json
POST /transaction/categories/
Authorization: Bearer <access_token>
{
    "name": "Food"
}
```

---

### Transactions

| URL | Method | Description | Token |
|-----|--------|--------|-------|
| `/transaction/transactions/` | GET | All transactions | Yes |
| `/transaction/transactions/` | POST | Create transaction | Yes |
| `/transaction/transactions/{id}/` | GET | Transaction detail | Yes |
| `/transaction/transactions/{id}/` | PUT | Update transaction | Yes |
| `/transaction/transactions/{id}/` | DELETE | Delete transaction | Yes |

```json
POST /transaction/transactions/
Authorization: Bearer <access_token>
{
    "type": "expense",
    "amount": 100,
    "currency": "USD",
    "category": "category-uuid",
    "description": "Cafe",
    "date": "2026-06-26T18:00:00"
}
```

#### Filters
```
GET /transaction/transactions/?type=income       — income only
GET /transaction/transactions/?type=expense      — expenses only
GET /transaction/transactions/?category=uuid     — by category
GET /transaction/transactions/?page=2            — pagination (20 items)
```

#### Currencies
| Code | Name |
|-----|------|
| SUM | Uzbek Sum |
| USD | Dollar |
| EUR | Euro |
| RUB | Ruble |

---

### Statistics

| URL | Method | Description | Token |
|-----|--------|--------|-------|
| `/transaction/statistics/` | GET | Income/expense statistics | Yes |

```
GET /transaction/statistics/                        — monthly, SUM
GET /transaction/statistics/?period=day             — daily
GET /transaction/statistics/?period=week            — weekly
GET /transaction/statistics/?period=month           — monthly
GET /transaction/statistics/?period=year            — yearly
GET /transaction/statistics/?period=all             — all time
GET /transaction/statistics/?currency=USD           — in USD
GET /transaction/statistics/?period=week&currency=EUR
```

Response:
```json
{
    "period": "month",
    "currency": "SUM",
    "income": 5000000,
    "expense": 2000000,
    "balance": 3000000,
    "income_by_category": {
        "Salary": "100%"
    },
    "expense_by_category": {
        "Food": "45%",
        "Transport": "30%",
        "Utilities": "25%"
    }
}
```

---

### PDF Report (in the background via Celery, sent to the Telegram bot)

| URL | Method | Description | Token |
|-----|--------|--------|-------|
| `/transaction/report/` | GET | Start sending the PDF report to the Telegram bot | Yes |

```
GET /transaction/report/                        — monthly, SUM
GET /transaction/report/?period=week            — weekly
GET /transaction/report/?period=all&currency=USD
```

**Note:** This endpoint no longer **downloads** the PDF file directly. Instead:

1. When a request is sent, the Django view adds a Celery task to the queue (`.delay()`) and immediately returns a response to the user (for example `"Report is being prepared and will be sent to the Telegram bot shortly"`).
2. The Celery worker runs in the background: it calculates the statistics, draws charts and pie charts with Matplotlib, and assembles the PDF report with ReportLab.
3. The finished PDF file is **automatically sent** to the user's Telegram bot chat via **Aiogram 3.12** (using the Bot API).

Response (returned immediately):
```json
{
    "message": "Hisobot tayyorlanmoqda, tez orada Telegram botga yuboriladi",
    "task_id": "celery-task-uuid"
}
```

The PDF contains:
- Income and expense dynamics (line chart)
- Expenses by category (pie chart)
- Income by category (pie chart)

---

## Password requirements
- At least 8 characters
- Letters and digits only
- Must not start with a digit

---

## Auth statuses (auth_status)

| Status | Description |
|-------|--------|
| NEW | Email + password entered |
| VERIFY | OTP verified |
| DONE | Profile completed |

---

## DOCKER - RUNNING THE PROJECT

### 1. Installation
- [ ] Install Docker Desktop (docker.com)
- [ ] Update WSL: `wsl --update --web-download`

### 2. Libraries
```bash
pip install gunicorn psycopg2-binary celery redis aiogram
pip freeze > requirements.txt
```

### 3. `config/celery.py`
```python
import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('config')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
```

### 4. `config/__init__.py`
```python
from .celery import app as celery_app

__all__ = ('celery_app',)
```

### 5. Additional settings in `settings.py`
```python
CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL')
CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
```

### 6. Dockerfile
```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

### 7. .dockerignore
```
.venv/
__pycache__/
*.pyc
.env
db.sqlite3
media/*
!media/.gitkeep
```

### 8. docker-compose.yml
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - db
      - redis

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: mydb
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: mypassword
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:alpine
    ports:
      - "6379:6379"

  celery:
    build: .
    command: celery -A config worker -l info
    env_file:
      - .env
    depends_on:
      - web
      - redis

volumes:
  postgres_data:
```

### 9. .env (for Docker)
```
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=127.0.0.1,localhost

DATABASE_URL=postgres://postgres:mypassword@db:5432/mydb

EMAIL_HOST_USER=email@gmail.com
EMAIL_HOST_PASSWORD=app-password

CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0

TELEGRAM_BOT_TOKEN=your-bot-token   # for running the bot via Aiogram
```

### 10. Running
```bash
docker-compose up --build -d
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

### 11. On an Ubuntu server
```bash
sudo apt install docker.io docker-compose
git clone <link>
# create a .env file
docker-compose up --build -d
docker-compose exec web python manage.py migrate
```

### 12. Checking logs (for debugging)
```bash
docker-compose logs -f celery      # Celery worker logs
docker-compose logs -f web         # Django/Gunicorn logs
```

---

## Postman link
https://documenter.getpostman.com/view/54877773/2sBXwyG6wk
