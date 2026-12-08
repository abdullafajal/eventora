from config.sentry import init_sentry

from .base import *  # noqa: F403
from .base import env

DEBUG = True
SECRET_KEY = env("DJANGO_SECRET_KEY")
# ".localhost" also allows organization subdomains such as acme.localhost.
ALLOWED_HOSTS = [".localhost", "localhost", "127.0.0.1", "backend"]
AUTH_COOKIE_SECURE = False

init_sentry(environment="local")
