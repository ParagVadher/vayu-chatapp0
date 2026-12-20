import os
import django
from django.core.asgi import get_asgi_application

# 1. Set the settings module FIRST
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chat_project.settings')

# 2. Initialize Django application state SECOND
django.setup()
asgi_application = get_asgi_application()

# 3. NOW it is safe to import Channels and your custom routing/middleware
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.security.websocket import AllowedHostsOriginValidator
from channels.sessions import SessionMiddlewareStack

# Import your local messaging modules here
from messaging.middleware import TokenAuthMiddleware
from messaging.routing import websocket_urlpatterns

# 4. Build the application router
application = ProtocolTypeRouter({
    'http': asgi_application,
    'websocket': AllowedHostsOriginValidator(
        SessionMiddlewareStack(
            TokenAuthMiddleware(
                URLRouter(
                    websocket_urlpatterns
                )
            )
        )
    ),
})
