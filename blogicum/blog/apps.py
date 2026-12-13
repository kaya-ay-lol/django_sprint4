"""Configure the blog application."""
from django.apps import AppConfig


class BlogConfig(AppConfig):
    """Register blog with Django."""

    name = 'blog'
    verbose_name = 'Блог'
