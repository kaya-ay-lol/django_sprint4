"""Render the information pages and custom error responses."""
from django.shortcuts import render


def csrf_failure(request, reason=''):
    """Render the error page for a CSRF rejection."""
    return render(request, 'pages/403csrf.html', status=403)


def page_not_found(request, exception):
    """Render the missing page error."""
    return render(request, 'pages/404.html', status=404)


def server_error(request):
    """Render a generic server error."""
    return render(request, 'pages/500.html', status=500)
