from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie


@ensure_csrf_cookie
def home_page(request):
    return render(request, 'index.html')


@ensure_csrf_cookie
def login_page(request):
    return render(request, 'login.html')


@ensure_csrf_cookie
def register_page(request):
    return render(request, 'register.html')


@ensure_csrf_cookie
def chat_page(request):
    """Serve the multiplexed 3-column chat dashboard at the main /chat/ route"""
    return render(request, 'chat-multiplexed.html')
