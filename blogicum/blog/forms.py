"""Forms for editing posts, comments, and profiles."""
from django import forms
from django.contrib.auth import get_user_model

from .models import Comment, Post


class PostForm(forms.ModelForm):
    """Editable fields for a blog post."""

    class Meta:
        """Configure the post form and publication date widget."""

        model = Post
        fields = ('title', 'text', 'pub_date', 'location', 'category', 'image')
        widgets = {
            'pub_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'},
            ),
        }


class CommentForm(forms.ModelForm):
    """Collect the text of a comment."""

    class Meta:
        """Expose the comment text field."""

        model = Comment
        fields = ('text',)


class ProfileForm(forms.ModelForm):
    """Edit the public profile and contact email."""

    class Meta:
        """Expose the fields the account owner may update."""

        model = get_user_model()
        fields = ('first_name', 'last_name', 'username', 'email')
