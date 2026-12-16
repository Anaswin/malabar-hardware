import os
from pathlib import Path

# 1️⃣ Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load a local .env file if one exists (copy .env.example to .env).
# python-dotenv is optional: without it, export the variables yourself.
try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / '.env')
except ImportError:
    pass


def env(name, default=''):
    return os.environ.get(name, default).strip()


# 2️⃣ Security
# Set DJANGO_SECRET_KEY in the environment for anything beyond local development.
SECRET_KEY = env('DJANGO_SECRET_KEY') or 'django-insecure-dev-only-key-change-me'

# Robust Security for Local Development
DEBUG = True
ALLOWED_HOSTS = ['*']

# SESSION-ANCHORED CSRF (Ultimate reliability for local dev)
CSRF_USE_SESSIONS = True
SESSION_SAVE_EVERY_REQUEST = True
SESSION_COOKIE_NAME = 'malabar_session'
CSRF_COOKIE_NAME = 'malabar_csrf'

# Relax flags to avoid browser-side blocking on HTTP
CSRF_COOKIE_HTTPONLY = False
SESSION_COOKIE_HTTPONLY = False
CSRF_COOKIE_SECURE = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_SAMESITE = 'Lax'

CSRF_TRUSTED_ORIGINS = [
    'http://127.0.0.1',
    'http://localhost',
    'http://127.0.0.1:8000',
    'http://localhost:8000',
    'http://0.0.0.0:8000',
    'http://0.0.0.0',
]

# 3️⃣ Installed apps
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Your App
    'shop',
]

# 4️⃣ Middleware
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'shop.middleware.SessionInitializationMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# 5️⃣ Root URL
ROOT_URLCONF = 'malabar_hardware.urls'

# 6️⃣ Templates
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # global templates folder
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'shop.context_processors.cart_renderer',
                'shop.context_processors.session_context',
            ],
        },
    },
]

# 7️⃣ WSGI
WSGI_APPLICATION = 'malabar_hardware.wsgi.application'

# 8️⃣ Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# 9️⃣ Password validators
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# 10️⃣ Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'
USE_I18N = True
USE_L10N = True
USE_TZ = True

# 11️⃣ Static files (CSS, JS, Images)
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / "static",  # your global static folder
]

# 12️⃣ Media files (Product images)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# 13️⃣ Default primary key field
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


LOGIN_REDIRECT_URL = '/admin-dashboard/'
LOGOUT_REDIRECT_URL = '/'


MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

LOGIN_URL = '/signin/'



# ============================================================
# Email (checkout OTP)
# ============================================================
# Credentials come from the environment, never from this file.
EMAIL_HOST = env('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(env('EMAIL_PORT', '587'))
EMAIL_USE_TLS = env('EMAIL_USE_TLS', 'True') == 'True'

EMAIL_HOST_USER = env('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = env('EMAIL_HOST_PASSWORD')

DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL') or EMAIL_HOST_USER or 'noreply@example.com'

# With no SMTP password configured, print OTP codes to the console instead of
# failing. A fresh clone therefore runs with no secrets set up at all.
if EMAIL_HOST_USER and EMAIL_HOST_PASSWORD:
    EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
else:
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# ============================================================
# Razorpay (test keys from your own dashboard)
# ============================================================
RAZORPAY_KEY_ID = env('RAZORPAY_KEY_ID')
RAZORPAY_KEY_SECRET = env('RAZORPAY_KEY_SECRET')

# ============================================================
# UPI QR payments
# ============================================================
# The merchant VPA encoded into the payment QR codes. Set UPI_ID in your
# environment to your own handle. The default is an obvious placeholder.
UPI_ID = env('UPI_ID') or 'your-upi@bank'