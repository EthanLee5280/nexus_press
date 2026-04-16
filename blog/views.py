from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import JsonResponse
from .models import Article, Comment, Category, Tag, UserProfile
from .forms import UserRegisterForm, ArticleForm, CommentForm, SearchForm


def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, '注册成功！欢迎加入Nexus Press！')
            return redirect('blog:home')
    else:
        form = UserRegisterForm()
    return render(request, 'blog/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'欢迎回来，{user.username}！')
            next_url = request.GET.get('next', 'blog:home')
            return redirect(next_url)
        else:
            messages.error(request, '用户名或密码错误')
    return render(request, 'blog/login.html')


def user_logout(request):
    logout(request)
    messages.info(request, '您已成功退出登录')
    return redirect('blog:home')


def home(request):
    articles = Article.objects.filter(is_published=True).select_related('author', 'category').prefetch_related('tags')
    categories = Category.objects.all()
    tags = Tag.objects.all()
    search_form = SearchForm(request.GET)
    
    category_id = request.GET.get('category')
    if category_id:
        articles = articles.filter(category_id=category_id)
    
    tag_id = request.GET.get('tag')
    if tag_id:
        articles = articles.filter(tags__id=tag_id)
    
    query = request.GET.get('query')
    if query:
        articles = articles.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        ).distinct()
    
    paginator = Paginator(articles, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'tags': tags,
        'search_form': search_form,
        'current_category': category_id,
        'current_tag': tag_id,
        'query': query,
    }
    return render(request, 'blog/home.html', context)


def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk, is_published=True)
    article.increase_views()
    
    comments = article.comments.filter(parent__isnull=True).select_related('author').prefetch_related('replies__author')
    
    if request.method == 'POST' and request.user.is_authenticated:
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.article = article
            comment.author = request.user
            parent_id = request.POST.get('parent_id')
            if parent_id:
                comment.parent_id = parent_id
            comment.save()
            messages.success(request, '评论发表成功！')
            return redirect('blog:article_detail', pk=pk)
    else:
        comment_form = CommentForm()
    
    context = {
        'article': article,
        'comments': comments,
        'comment_form': comment_form,
    }
    return render(request, 'blog/article_detail.html', context)


@login_required
def article_create(request):
    if not request.user.profile.is_admin:
        messages.error(request, '您没有权限发布文章')
        return redirect('blog:home')
    
    if request.method == 'POST':
        form = ArticleForm(request.POST)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            
            new_tags_str = form.cleaned_data.get('new_tags', '')
            if new_tags_str:
                new_tag_names = [tag.strip() for tag in new_tags_str.split(',') if tag.strip()]
                new_tags = []
                for tag_name in new_tag_names:
                    tag, created = Tag.objects.get_or_create(name=tag_name)
                    new_tags.append(tag)
            
            article.save()
            form.save_m2m()
            
            if new_tags_str:
                article.tags.add(*new_tags)
            
            messages.success(request, '文章发布成功！')
            return redirect('blog:article_detail', pk=article.pk)
    else:
        form = ArticleForm()
    
    context = {
        'form': form,
        'title': '发布文章',
    }
    return render(request, 'blog/article_form.html', context)


@login_required
def article_update(request, pk):
    article = get_object_or_404(Article, pk=pk)
    
    if not (request.user.profile.is_admin or request.user == article.author):
        messages.error(request, '您没有权限编辑此文章')
        return redirect('blog:home')
    
    if request.method == 'POST':
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            article = form.save(commit=False)
            
            new_tags_str = form.cleaned_data.get('new_tags', '')
            if new_tags_str:
                new_tag_names = [tag.strip() for tag in new_tags_str.split(',') if tag.strip()]
                for tag_name in new_tag_names:
                    tag, created = Tag.objects.get_or_create(name=tag_name)
                    article.tags.add(tag)
            
            article.save()
            form.save_m2m()
            
            messages.success(request, '文章更新成功！')
            return redirect('blog:article_detail', pk=article.pk)
    else:
        form = ArticleForm(instance=article)
    
    context = {
        'form': form,
        'article': article,
        'title': '编辑文章',
    }
    return render(request, 'blog/article_form.html', context)


@login_required
def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk)
    
    if not (request.user.profile.is_admin or request.user == article.author):
        messages.error(request, '您没有权限删除此文章')
        return redirect('blog:home')
    
    if request.method == 'POST':
        article.delete()
        messages.success(request, '文章已删除')
        return redirect('blog:home')
    
    return render(request, 'blog/article_confirm_delete.html', {'article': article})


def search(request):
    query = request.GET.get('query', '')
    articles = Article.objects.filter(is_published=True)
    
    if query:
        articles = articles.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        ).distinct()
    
    paginator = Paginator(articles, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'query': query,
        'search_form': SearchForm(request.GET),
    }
    return render(request, 'blog/search_results.html', context)


def category_articles(request, pk):
    category = get_object_or_404(Category, pk=pk)
    articles = Article.objects.filter(category=category, is_published=True).select_related('author').prefetch_related('tags')
    
    paginator = Paginator(articles, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'category': category,
        'search_form': SearchForm(),
    }
    return render(request, 'blog/category_articles.html', context)


def tag_articles(request, pk):
    tag = get_object_or_404(Tag, pk=pk)
    articles = Article.objects.filter(tags=tag, is_published=True).select_related('author', 'category').prefetch_related('tags')
    
    paginator = Paginator(articles, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'tag': tag,
        'search_form': SearchForm(),
    }
    return render(request, 'blog/tag_articles.html', context)
