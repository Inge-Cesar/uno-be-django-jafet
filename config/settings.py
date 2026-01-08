import os
from pathlib import Path
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Configuración general
SECRET_KEY = os.getenv("SECRET_KEY", "clave-dev")
DEBUG = os.getenv("DEBUG", "True") == "True"
ALLOWED_HOSTS = ["*"]

# Apps instaladas
INSTALLED_APPS = [
    # Apps de Django (el orden puede ser importante)
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.staticfiles",
    # Apps de terceros
    "corsheaders",
    "graphene_django",
    # Tu app local
    "mvc",
]

# Middleware
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "utils.jwt_utils.JWTMiddleware",
]

# Configuración de URLs
ROOT_URLCONF = "config.urls"

# Base de datos PostgreSQL
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DB_NAME"),
        "USER": os.getenv("DB_USER"),
        "PASSWORD": os.getenv("DB_PASSWORD"),
        "HOST": os.getenv("DB_HOST", "localhost"),
        "PORT": os.getenv("DB_PORT", "5432"),
    }
}

# Templates (necesario para GraphiQL)
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.template.context_processors.csrf",
                "django.template.context_processors.i18n",
                "django.template.context_processors.media",
                "django.template.context_processors.static",
                "django.template.context_processors.tz",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# Graphene
GRAPHENE = {
    "SCHEMA": "config.schema.schema", # Apunta al nuevo schema.py
}

# Internacionalización
LANGUAGE_CODE = "es"
TIME_ZONE = "America/La_Paz"
USE_TZ = True

# Archivos estáticos
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'static'

# ==============================================================================
# CONFIGURACIÓN DE CORS
# ==============================================================================
CORS_ALLOW_CREDENTIALS = True

# En desarrollo, permitimos cualquier origen para facilitar la conexión del frontend.
if DEBUG:
    CORS_ALLOW_ALL_ORIGINS = True
else:
    # ⚠️ En producción, deberías restringir esto a los dominios de tu frontend.
    # CORS_ALLOWED_ORIGINS = os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
    CORS_ALLOWED_ORIGINS = [] # Reemplazar con la variable de entorno en producción

# ==============================================================================
# CONFIGURACIÓN DE ARCHIVOS MEDIA (PARA SUBIDAS DE USUARIOS)
# ==============================================================================
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
