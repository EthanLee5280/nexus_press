from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.db.models import Q
from .models import Article, Category, Tag, Comment
from .forms import UserRegistrationForm, ArticleForm, CommentForm, SearchForm


def article_list(request):
    articles = Article.objects.filter(status='published').select_related('author', 'category').prefetch_related('tags')
    search_form = SearchForm(request.GET or None)
    
    if search_form.is_valid() and search_form.cleaned_data['query']:
        query = search_form.cleaned_data['query']
        articles = articles.filter(
            Q(title__icontains=query) | 
            Q(content__icontains=query) |
            Q(excerpt__icontains=query)
        )
    
    categories = Category.objects.all()
    tags = Tag.objects.all()
    
    context = {
        'articles': articles,
        'categories': categories,
        'tags': tags,
        'search_form': search_form,
    }
    return render(request, 'blog/article/list.html', context)


def article_detail(request, pk):
    article = get_object_or_404(
        Article.objects.select_related('author', 'category').prefetch_related('tags', 'comments__author'),
        pk=pk,
        status='published'
    )
    
    article.increment_view_count()
    comments = article.comments.filter(active=True)
    new_comment = None
    
    if request.method == 'POST' and request.user.is_authenticated:
        comment_form = CommentForm(data=request.POST)
        if comment_form.is_valid():
            new_comment = comment_form.save(commit=False)
            new_comment.article = article
            new_comment.author = request.user
            new_comment.save()
            messages.success(request, 'Your comment has been added successfully!')
            return redirect('article_detail', pk=pk)
    else:
        comment_form = CommentForm()
    
    context = {
        'article': article,
        'comments': comments,
        'new_comment': new_comment,
        'comment_form': comment_form,
    }
    return render(request, 'blog/article/detail.html', context)


def category_filter(request, slug):
    category = get_object_or_404(Category, slug=slug)
    articles = Article.objects.filter(status='published', category=category).select_related('author', 'category')
    categories = Category.objects.all()
    tags = Tag.objects.all()
    search_form = SearchForm()
    
    context = {
        'articles': articles,
        'category': category,
        'categories': categories,
        'tags': tags,
        'search_form': search_form,
    }
    return render(request, 'blog/article/list.html', context)


def tag_filter(request, slug):
    tag = get_object_or_404(Tag, slug=slug)
    articles = Article.objects.filter(status='published', tags=tag).select_related('author', 'category')
    categories = Category.objects.all()
    tags = Tag.objects.all()
    search_form = SearchForm()
    
    context = {
        'articles': articles,
        'tag': tag,
        'categories': categories,
        'tags': tags,
        'search_form': search_form,
    }
    return render(request, 'blog/article/list.html', context)


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration successful. You can now log in.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'blog/auth/register.html', {'form': form})


@login_required
def article_create(request):
    if not request.user.is_staff:
        messages.error(request, 'Only administrators can publish articles.')
        return redirect('article_list')
    
    if request.method == 'POST':
        form = ArticleForm(request.POST)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            form.save_m2m()
            messages.success(request, 'Article created successfully!')
            return redirect('article_list')
    else:
        form = ArticleForm()
    return render(request, 'blog/article/form.html', {'form': form, 'title': 'Create Article'})


@login_required
def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    
    if not request.user.is_staff or request.user != article.author:
        messages.error(request, 'You do not have permission to edit this article.')
        return redirect('article_list')
    
    if request.method == 'POST':
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, 'Article updated successfully!')
            return redirect('article_list')
    else:
        form = ArticleForm(instance=article)
    return render(request, 'blog/article/form.html', {'form': form, 'title': 'Edit Article'})
