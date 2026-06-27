# Kirim-Chiqim API

Django Rest Framework yordamida yozilgan JWT autentifikatsiyali Kirim-Chiqim boshqaruv tizimi.

## Texnologiyalar

- Python 3.12
- Django + Django REST Framework
- SimpleJWT (autentifikatsiya)
- SQLite (development)
- Matplotlib + ReportLab (PDF hisobot)
- drf-spectacular (Swagger)

---

## O'rnatish bosqichlari

### 1. Reponi clone qiling
```bash
git clone <github_link>
cd imtixon_DRF
```

### 2. Virtual environment
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Kutubxonalarni o'rnating
```bash
pip install -r requirements.txt
```

### 4. .env fayl yarating
```
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
EMAIL_HOST_USER=email@gmail.com
EMAIL_HOST_PASSWORD=app-password
OTP_EXPIRY_MINUTES=2
```

### 5. Migratsiya
```bash
python manage.py migrate
```

### 6. Superuser yarating
```bash
python manage.py createsuperuser
```

### 7. Serverni ishga tushiring
```bash
python manage.py runserver
```

### 8. Swagger
```
http://127.0.0.1:8000/api/docs/
```

---

## Ko'p bosqichli Ro'yxatdan o'tish

```
1-bosqich: Email + Parol kiritiladi
2-bosqich: Emailga OTP kod yuboriladi, tasdiqlanadi
3-bosqich: First name, Last name, Username to'ldiriladi
```

---

## API Endpointlar

### Foydalanuvchi (Users)

| URL | Method | Tavsif | Token |
|-----|--------|--------|-------|
| `/user/signup/` | POST | Ro'yxatdan o'tish (email + parol) | Yo'q |
| `/user/code-verify/` | POST | OTP kodni tasdiqlash | Yo'q |
| `/user/update-info/` | PUT | Profil to'ldirish (ism, familiya) | Ha (VERIFY) |
| `/user/edit-profile/` | PUT | Profil tahrirlash | Ha (DONE) |
| `/user/login/` | POST | Kirish (email yoki username) | Yo'q |
| `/user/logout/` | POST | Chiqish (refresh token blacklist) | Ha |

### Signup - 1-bosqich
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

### Signup - 2-bosqich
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

### Signup - 3-bosqich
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
    "login": "user@gmail.com",   // email yoki username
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

### Profil tahrirlash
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

### Kategoriyalar (Categories)

| URL | Method | Tavsif | Token |
|-----|--------|--------|-------|
| `/transaction/categories/` | GET | Barcha kategoriyalar | Ha |
| `/transaction/categories/` | POST | Kategoriya yaratish | Ha |
| `/transaction/categories/{id}/` | GET | Kategoriya detail | Ha |
| `/transaction/categories/{id}/` | PUT | Kategoriya yangilash | Ha |
| `/transaction/categories/{id}/` | DELETE | Kategoriya o'chirish | Ha |

```json
POST /transaction/categories/
Authorization: Bearer <access_token>
{
    "name": "Oziq-ovqat"
}
```

---

### Tranzaksiyalar (Transactions)

| URL | Method | Tavsif | Token |
|-----|--------|--------|-------|
| `/transaction/transactions/` | GET | Barcha tranzaksiyalar | Ha |
| `/transaction/transactions/` | POST | Tranzaksiya yaratish | Ha |
| `/transaction/transactions/{id}/` | GET | Tranzaksiya detail | Ha |
| `/transaction/transactions/{id}/` | PUT | Tranzaksiya yangilash | Ha |
| `/transaction/transactions/{id}/` | DELETE | Tranzaksiya o'chirish | Ha |

```json
POST /transaction/transactions/
Authorization: Bearer <access_token>
{
    "type": "expense",
    "amount": 100,
    "currency": "USD",
    "category": "category-uuid",
    "description": "Kafe",
    "date": "2026-06-26T18:00:00"
}
```

#### Filterlar
```
GET /transaction/transactions/?type=income       — faqat kirimlar
GET /transaction/transactions/?type=expense      — faqat chiqimlar
GET /transaction/transactions/?category=uuid     — kategoriya bo'yicha
GET /transaction/transactions/?page=2            — sahifalash (20 ta)
```

#### Valyutalar
| Kod | Nomi |
|-----|------|
| SUM | So'm |
| USD | Dollar |
| EUR | Euro |
| RUB | Rubl |

---

### Statistika

| URL | Method | Tavsif | Token |
|-----|--------|--------|-------|
| `/transaction/statistics/` | GET | Kirim/Chiqim statistikasi | Ha |

```
GET /transaction/statistics/                        — oylik, SUM
GET /transaction/statistics/?period=day             — kunlik
GET /transaction/statistics/?period=week            — haftalik
GET /transaction/statistics/?period=month           — oylik
GET /transaction/statistics/?period=year            — yillik
GET /transaction/statistics/?period=all             — barcha vaqt
GET /transaction/statistics/?currency=USD           — USD da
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
        "Maosh": "100%"
    },
    "expense_by_category": {
        "Oziq-ovqat": "45%",
        "Transport": "30%",
        "Kommunal": "25%"
    }
}
```

---

### PDF Hisobot

| URL | Method | Tavsif | Token |
|-----|--------|--------|-------|
| `/transaction/report/` | GET | PDF hisobot yuklab olish | Ha |

```
GET /transaction/report/                        — oylik, SUM
GET /transaction/report/?period=week            — haftalik
GET /transaction/report/?period=all&currency=USD
```

PDF ichida:
- Kirim va Chiqim dinamikasi (chiziqli grafik)
- Chiqim kategoriyalar kesimida (doira diagram)
- Kirim kategoriyalar kesimida (doira diagram)

---

## Parol talablari
- Kamida 8 ta belgi
- Faqat harf va raqamlardan iborat
- Raqam bilan boshlanmasin

---

## Auth holatlari (auth_status)

| Holat | Tavsif |
|-------|--------|
| NEW | Email + parol kiritildi |
| VERIFY | OTP tasdiqlandi |
| DONE | Profil to'ldirildi |

---

## DOCKER - LOYIHANI ISHGA TUSHIRISH

### 1. O'rnatishlar
- [ ] Docker Desktop o'rnatish (docker.com)
- [ ] WSL yangilash: `wsl --update --web-download`

### 2. Kutubxonalar
```bash
pip install gunicorn psycopg2-binary
pip freeze > requirements.txt
```

### 3. Dockerfile
```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

### 4. .dockerignore
```
.venv/
__pycache__/
*.pyc
.env
db.sqlite3
media/*
!media/.gitkeep
```

### 5. docker-compose.yml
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

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: mydb
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: mypassword
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### 6. .env (Docker uchun)
```
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=127.0.0.1,localhost

DATABASE_URL=postgres://postgres:mypassword@db:5432/mydb

EMAIL_HOST_USER=email@gmail.com
EMAIL_HOST_PASSWORD=app-password
```

### 7. Ishga tushirish
```bash
docker-compose up --build
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

### 8. Ubuntu serverda
```bash
sudo apt install docker.io docker-compose
git clone <link>
# .env fayl yarating
docker-compose up --build -d
docker-compose exec web python manage.py migrate
```

# Postman uchun link
https://documenter.getpostman.com/view/54877773/2sBXwyG6wk
