"""
ASGI config for movie_recommend project.
"""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'movie_recommend.settings')

application = get_asgi_application()



