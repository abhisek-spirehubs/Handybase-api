### 1. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```


**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate


### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### Run- 
python manage.py runserver


### 3. Configure Environment

Create a `.env` file in the project root:

```env
# Django
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# MongoDB
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/
DATABASE_NAME=handybase-django

# Email (Gmail SMTP example)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=Handybase <noreply@handybase.com>

# Site URL
SITE_URL=http://localhost:8000
```

### 4. Run Development Server

```bash
python manage.py runserver
```

Visit: http://localhost:8000

> Email is printed to console in development (configure SMTP in `.env` for production).

## Seed users

```bash
python scripts/seed_admin.py
```

## Pages

| URL | Description |
|-----|-------------|
| `/login/` | Sign in |
| `/register/` | Create account |
| `/verify-email/?token=` | Email verification |
| `/forgot-password/` | Request reset link |
| `/reset-password/?token=` | Reset password |
| `/dashboard/` | Protected home (login required) |
| `/change-password/` | Change password (login required) |
| `/logout/` | Sign out (POST) |

---

## Project Structure

```
sushil@Abhisek-HP-Compaq-Pro-6300-SFF:~/Downloads/django_fullstack2$ tree -I '__pycache__|venv'
.
├── handybase
│   ├── apps
│   │   ├── accounts
│   │   │   ├── api
│   │   │   │   ├── __init__.py
│   │   │   │   └── v1
│   │   │   │       ├── auth
│   │   │   │       │   ├── __init__.py
│   │   │   │       │   ├── serializers.py
│   │   │   │       │   ├── urls.py
│   │   │   │       │   └── views.py
│   │   │   │       ├── __init__.py
│   │   │   │       ├── urls.py
│   │   │   │       └── users
│   │   │   │           ├── __init__.py
│   │   │   │           ├── serializers.py
│   │   │   │           ├── urls.py
│   │   │   │           └── views.py
│   │   │   ├── apps.py
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── services.py
│   │   │   ├── urls.py
│   │   │   └── views.py
│   │   └── __init__.py
│   ├── core
│   │   ├── auth_backends.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── exceptions.py
│   │   ├── __init__.py
│   │   ├── middleware.py
│   │   ├── models.py
│   │   ├── security.py
│   │   └── utils
│   │       ├── context.py
│   │       ├── email.py
│   │       ├── __init__.py
│   │       └── logger.py
│   ├── __init__.py
│   ├── media
│   │   └── profile_images
│   │       ├── 69ea06279a66c32db44bf809_89262cdb.png
│   │       ├── 69ea06279a66c32db44bf809_a754866a.png
│   │       ├── 69ea19589df08437d2e0de50_17860aa5.png
│   │       ├── 69ea19589df08437d2e0de50_58adc5f3.png
│   │       ├── 69ea19589df08437d2e0de50_762c7c86.png
│   │       ├── 69ea19589df08437d2e0de50_8f956235.png
│   │       └── 69eb03f33b665bb0fdcc7606_4014f6f9.png
│   ├── static
│   │   ├── css
│   │   │   └── main.css
│   │   ├── img
│   │   └── js
│   │       └── main.js
│   ├── templates
│   │   ├── accounts
│   │   │   ├── change_password.html
│   │   │   ├── dashboard.html
│   │   │   ├── forgot_password.html
│   │   │   ├── login.html
│   │   │   ├── profile.html
│   │   │   ├── register.html
│   │   │   ├── resend_verification.html
│   │   │   ├── reset_password.html
│   │   │   └── _user_row.html
│   │   └── base.html
│   ├── urls.py
│   └── wsgi.py
├── logs
│   └── django.log
├── manage.py
├── README.md
├── requirements.txt
├── scripts
│   └── seed_admin.py
└── STRUCTURE_VERIFICATION.md

20 directories, 58 files

```

---

## Key Features

✅ **MongoDB with MongoEngine** — Flexible NoSQL database  
✅ **Signed-Cookie Sessions** — Stateless authentication  
✅ **Email Verification** — Email confirmation workflow  
✅ **Password Reset** — Secure token-based recovery  
✅ **Role-Based Access** — Admin, Service Provider, Client  
✅ **Service Layer** — Business logic separated from views  
✅ **Custom Middleware** — MongoEngine user loading  
✅ **REST API Ready** — Structure for DRF integration  
✅ **Environment Config** — `.env` for dev/prod  
✅ **Comprehensive Logging** — File and console output  

---

## Architecture

### Service Layer
Business logic is in `services.py`:
- `AccountService.create_user()`
- `AccountService.authenticate()`
- `AccountService.verify_email()`
- `AccountService.request_password_reset()`
- `AccountService.reset_password()`
- `AccountService.change_password()`

### Middleware & Decorators
- `MongoAuthMiddleware` — Loads user from session
- `@login_required_mongo` — Protect views
- `@redirect_if_logged_in` — Redirect logged-in users

---

## Troubleshooting

### MongoDB Connection Error
```bash
# Verify MONGO_URI is set
echo $MONGO_URI

# Test connection
python manage.py shell
>>> from handybase.apps.accounts.models import User
>>> User.objects()
```

### Email Not Sending
- **Development:** Check console (emails printed)
- **Production:** Configure SMTP in `.env`
- **Gmail:** Use App Password (not account password)

### Static Files Not Loading
```bash
python manage.py collectstatic --noinput
```

---

## License

MIT
