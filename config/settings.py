from pathlib import Path
from django.core.management.utils import get_random_secret_key
BASE_DIR = Path(__file__).resolve().parent.parent
secret_file = BASE_DIR / '.local-secret'
if not secret_file.exists():
    secret_file.write_text(get_random_secret_key())
SECRET_KEY = secret_file.read_text()
# FLAW 3: detailed diagnostic pages disclose internal configuration.
# VULNERABLE 3 START
DEBUG = True
# VULNERABLE 3 END
# FIX 3 START
# DEBUG = False
# FIX 3 END
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'testserver']
INSTALLED_APPS = ['django.contrib.auth', 'django.contrib.contenttypes', 'django.contrib.sessions', 'notes']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware', 'django.contrib.sessions.middleware.SessionMiddleware', 'django.middleware.common.CommonMiddleware', 'django.middleware.csrf.CsrfViewMiddleware', 'django.contrib.auth.middleware.AuthenticationMiddleware', 'django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF = 'config.urls'
TEMPLATES = [{'BACKEND': 'django.template.backends.django.DjangoTemplates', 'DIRS': [], 'APP_DIRS': True, 'OPTIONS': {'context_processors': ['django.template.context_processors.request', 'django.contrib.auth.context_processors.auth']}}]
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'db.sqlite3'}}
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 12}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
]
LOGIN_URL = '/login/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
USE_TZ = True
LOGGING = {'version': 1, 'disable_existing_loggers': False,
 'formatters': {'audit': {'format': '{asctime} {levelname} {message}', 'style': '{'}},
 'handlers': {'audit': {'class': 'logging.FileHandler', 'filename': BASE_DIR / 'security.log', 'formatter': 'audit'}},
 'loggers': {'notes.security': {'handlers': ['audit'], 'level': 'INFO', 'propagate': False}}}
