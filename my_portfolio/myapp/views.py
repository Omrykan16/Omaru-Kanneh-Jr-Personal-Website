from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import BlogPostForm
from .models import BlogPost


def superuser_required(view_func):
    return user_passes_test(
        lambda user: user.is_authenticated and user.is_superuser,
        login_url='admin:login',
    )(view_func)


def home(request):
    return render(request, 'index.html')


def about(request):
    return render(request, 'about.html')


def contact(request):
    return render(request, 'contact.html')


def blog(request):
    posts = BlogPost.objects.all()
    if not (request.user.is_authenticated and request.user.is_superuser):
        posts = posts.filter(published=True)
    page_obj = Paginator(posts, 6).get_page(request.GET.get('page'))
    return render(request, 'blog.html', {
        'page_obj': page_obj,
        'form': BlogPostForm(),
    })


def blog_article(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    if not post.published and not (
        request.user.is_authenticated and request.user.is_superuser
    ):
        from django.http import Http404
        raise Http404
    return render(request, 'blog.html', {'article': post})


@superuser_required
def blog_create(request):
    if request.method != 'POST':
        return redirect('blog')
    form = BlogPostForm(request.POST, request.FILES)
    if form.is_valid():
        post = form.save(commit=False)
        if post.published:
            post.published_at = timezone.now()
            post.publisher = request.user
        post.save()
        messages.success(request, 'Article created.')
    else:
        messages.error(request, 'Please correct the errors in the article form.')
        return render(request, 'blog.html', {
            'page_obj': Paginator(
                BlogPost.objects.all() if request.user.is_superuser
                else BlogPost.objects.filter(published=True), 6
            ).get_page(request.GET.get('page')),
            'form': form,
        }, status=400)
    return redirect('blog')


@superuser_required
def blog_edit(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    if request.method == 'POST':
        was_published = post.published
        form = BlogPostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            post = form.save(commit=False)
            if post.published:
                if not was_published:
                    post.published_at = timezone.now()
                    post.publisher = request.user
            else:
                post.published_at = None
                post.publisher = None
            post.save()
            messages.success(request, 'Article updated.')
            return redirect('blog_article', slug=post.slug)
    else:
        form = BlogPostForm(instance=post)
    return render(request, 'blog.html', {'form': form, 'editing': post})


@superuser_required
def blog_delete(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Article deleted.')
    return redirect('blog')