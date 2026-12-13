"""Database models for posts, categories, and locations."""
from django.conf import settings
from django.db import models


class PublishedEntry(models.Model):
    """Shared publication status and creation date."""

    is_published = models.BooleanField(
        'Опубликовано', default=True,
        help_text='Снимите галочку, чтобы скрыть публикацию.',
    )
    created_at = models.DateTimeField('Добавлено', auto_now_add=True)

    class Meta:
        """Keep shared fields on the concrete models."""

        abstract = True


class Category(PublishedEntry):
    """A thematic category for blog posts."""

    title = models.CharField('Заголовок', max_length=256)
    description = models.TextField('Описание')
    slug = models.SlugField(
        'Идентификатор', unique=True,
        help_text=('Идентификатор страницы для URL; разрешены символы '
                   'латиницы, цифры, дефис и подчёркивание.'),
    )

    class Meta:
        """Set the names displayed in the admin."""

        verbose_name = 'категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        """Return the category title."""
        return self.title


class Location(PublishedEntry):
    """An optional geographic label for posts."""

    name = models.CharField('Название места', max_length=256)

    class Meta:
        """Set the names displayed in the admin."""

        verbose_name = 'местоположение'
        verbose_name_plural = 'Местоположения'

    def __str__(self):
        """Return the location name."""
        return self.name


class Post(PublishedEntry):
    """A diary entry by one author."""

    title = models.CharField('Заголовок', max_length=256)
    image = models.ImageField('Фото', upload_to='post_images/', blank=True)
    text = models.TextField('Текст')
    pub_date = models.DateTimeField(
        'Дата и время публикации',
        help_text=('Если установить дату и время в будущем — '
                   'можно делать отложенные публикации.'),
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        verbose_name='Автор публикации',
    )
    location = models.ForeignKey(
        Location, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Местоположение',
    )
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True,
        verbose_name='Категория',
    )

    class Meta:
        """Order posts newest first and localize the model names."""

        ordering = ('-pub_date', '-pk')
        verbose_name = 'публикация'
        verbose_name_plural = 'Публикации'

    def __str__(self):
        """Return the post title."""
        return self.title


class Comment(models.Model):
    """A comment by one user on one post."""

    post = models.ForeignKey(Post, on_delete=models.CASCADE,
                             related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL,
                               on_delete=models.CASCADE)
    text = models.TextField('Текст комментария')
    created_at = models.DateTimeField('Добавлено', auto_now_add=True)

    class Meta:
        """Show the earliest comments first."""

        ordering = ('created_at', 'pk')

    def __str__(self):
        """Return the comment text."""
        return self.text
