setting from .settings.base import *

ALLOWED_HOSTS = [
    '*',  # Pour simplifier en dev
]

CORS_ALLOW_ALL_ORIGINS = True  # ✅ Pour le développement

INSTALLED_APPS = [
    ...
    'rest_framework',
    'rest_framework_simplejwt',  # ✅ Ajoute si manquant
    'rest_framework_simplejwt.token_blacklist',  # ✅ Pour le logout
    'corsheaders',
    ...
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # ✅ En premier !
    'django.middleware.common.CommonMiddleware',
    ...
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',  # ✅ AJOUTE ÇA
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',  # Garder pour debug
    ]
}

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'isidore_db',
        'USER': 'isidore',
        'PASSWORD': 'Isidore04',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
