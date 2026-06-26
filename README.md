# Kirim-Chiqim Ilovasi (DRF)

Foydalanuvchilarning moliyaviy kirim va chiqimlarini boshqarish uchun REST API.

## Texnologiyalar

- Python 3.12
- Django + Django REST Framework
- SimpleJWT (autentifikatsiya)
- PostgreSQL / SQLite
- Matplotlib + ReportLab (PDF hisobot)

## O'rnatish

```bash
git clone https://github.com/username/loyiha.git
cd loyiha
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

`.env` fayl yarating:
```
SECRET_KEY=django-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
EMAIL_HOST_USER=email@gmail.com
EMAIL_HOST_PASSWORD=parol
```

```bash
python manage.py migrate
python manage.py runserver
```

## API Endpointlar

### Foydalanuvchi

| Method | URL | Tavsif |
|--------|-----|--------|
| POST | `/user/signup/` | Ro'yxatdan o'tish |
| POST | `/user/code-verify/` | OTP tasdiqlash |
| PUT | `/user/update-info/` | Profil to'ldirish |
| PUT | `/user/edit-profile/` | Profil tahrirlash |
| POST | `/user/login/` | Kirish |
| POST | `/user/logout/` | Chiqish |

### Tranzaksiyalar

| Method | URL | Tavsif |
|--------|-----|--------|
| GET/POST | `/transaction/categories/` | Kategoriyalar |
| GET/POST | `/transaction/transactions/` | Tranzaksiyalar |
| GET | `/transaction/transactions/?type=income` | Kirimlar |
| GET | `/transaction/transactions/?type=expense` | Chiqimlar |
| GET | `/transaction/statistics/` | Statistika |
| GET | `/transaction/report/` | PDF hisobot |

### Statistika parametrlari