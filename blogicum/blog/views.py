"""Render and manage posts, comments, and user profiles."""
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post


def public_post():
    """Describe posts visible to all visitors."""
    return Q(
        is_published=True, pub_date__lte=timezone.now(),
        category__is_published=True,
    )


def visible_post(request, id):
    """Retrieve a public post or one owned by the visitor."""
    visible = public_post()
    if request.user.is_authenticated:
        visible |= Q(author=request.user)
    return get_object_or_404(
        Post.objects.select_related('author', 'category', 'location')
        .filter(visible), pk=id,
    )


def page_for(request, posts):
    """Annotate the comment counts and paginate the posts."""
    posts = posts.select_related('author', 'category', 'location')
    posts = posts.annotate(comment_count=Count('comments')).order_by(
        '-pub_date', '-pk',
    )
    return Paginator(posts, 10).get_page(request.GET.get('page'))


def index(request):
    """Show the public feed."""
    return render(request, 'blog/index.html', {
        'page_obj': page_for(request, Post.objects.filter(public_post())),
    })


def category_posts(request, category_slug):
    """Show public posts in a published category."""
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True,
    )
    posts = Post.objects.filter(public_post(), category=category)
    return render(request, 'blog/category.html', {
        'category': category, 'page_obj': page_for(request, posts),
    })


def profile(request, username):
    """Show a user profile and its posts visible to the visitor."""
    owner = get_object_or_404(get_user_model(), username=username)
    posts = Post.objects.filter(author=owner)
    if request.user != owner:
        posts = posts.filter(public_post())
    return render(request, 'blog/profile.html', {
        'profile': owner, 'page_obj': page_for(request, posts),
    })


@login_required
def edit_profile(request):
    """Allow an account owner to update their details."""
    form = ProfileForm(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/user.html', {'form': form})


def show_post(request, post, form=None):
    """Render a post with its comments and comment form."""
    return render(request, 'blog/detail.html', {
        'post': post, 'comments': post.comments.select_related('author'),
        'form': CommentForm() if form is None else form,
    })


def post_detail(request, id):
    """Show a visible post and its comments."""
    return show_post(request, visible_post(request, id))


@login_required
def create_post(request):
    """Create a post on behalf of the logged-in author."""
    form = PostForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, id):
    """Allow the author to edit a post."""
    post = visible_post(request, id)
    if post.author != request.user:
        return redirect('blog:post_detail', id=id)
    form = PostForm(request.POST or None, request.FILES or None,
                    instance=post)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', id=id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, id):
    """Confirm and delete a post owned by the visitor."""
    post = visible_post(request, id)
    if post.author != request.user:
        return redirect('blog:post_detail', id=id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:index')
    return render(request, 'blog/create.html', {
        'form': PostForm(instance=post),
    })


@login_required
@require_POST
def add_comment(request, id):
    """Add a comment to a visible post."""
    post = visible_post(request, id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        return redirect('blog:post_detail', id=id)
    return show_post(request, post, form)


@login_required
def edit_comment(request, id, comment_id):
    """Allow the author to edit a comment."""
    post = visible_post(request, id)
    comment = get_object_or_404(Comment, post=post, pk=comment_id)
    if comment.author != request.user:
        return redirect('blog:post_detail', id=id)
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', id=id)
    return render(request, 'blog/comment.html', {
        'form': form, 'comment': comment,
    })


@login_required
def delete_comment(request, id, comment_id):
    """Confirm and delete a comment owned by the visitor."""
    post = visible_post(request, id)
    comment = get_object_or_404(Comment, post=post, pk=comment_id)
    if comment.author != request.user:
        return redirect('blog:post_detail', id=id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', id=id)
    return render(request, 'blog/comment.html', {'comment': comment})
