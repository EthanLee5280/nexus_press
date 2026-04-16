from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q, Count
from django.urls import reverse_lazy
from django.utils import timezone
from django.core.paginator import Paginator
from django.http import JsonResponse
from .models import User, Article, Category, Tag, Comment
from .forms import UserRegisterForm, ArticleForm, CommentForm, SearchForm


# ==================== 首页和文章列表视图 ====================

class HomeView(ListView):
    """首页视图"""
    model = Article
    template_name = 'blog/home.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        return Article.objects.filter(status='published').select_related('author', 'category').prefetch_related('tags')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.annotate(article_count=Count('articles'))
        context['tags'] = Tag.objects.annotate(article_count=Count('articles'))[:20]
        context['hot_articles'] = Article.objects.filter(status='published').order_by('-views')[:5]
        context['search_form'] = SearchForm()
        return context


class ArticleListView(ListView):
    """文章列表视图"""
    model = Article
    template_name = 'blog/article_list.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        return Article.objects.filter(status='published').select_related('author', 'category').prefetch_related('tags')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.annotate(article_count=Count('articles'))
        context['tags'] = Tag.objects.annotate(article_count=Count('articles'))[:20]
        context['search_form'] = SearchForm()
        return context


class ArticleDetailView(DetailView):
    """文章详情视图"""
    model = Article
    template_name = 'blog/article_detail.html'
    context_object_name = 'article'
    slug_url_kwarg = 'slug'

    def get_queryset(self):
        return Article.objects.filter(status='published').select_related('author', 'category').prefetch_related('tags')

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        # 增加阅读量
        self.object.increase_views()
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # 获取评论
        comments = self.object.comments.filter(is_approved=True, parent=None).select_related('author').prefetch_related('replies')
        context['comments'] = comments
        context['comment_form'] = CommentForm()
        context['comment_count'] = self.object.comments.filter(is_approved=True).count()
        
        # 相关文章
        context['related_articles'] = Article.objects.filter(
            status='published',
            category=self.object.category
        ).exclude(id=self.object.id)[:4]
        
        # 上一篇/下一篇
        context['prev_article'] = Article.objects.filter(
            status='published',
            published_at__lt=self.object.published_at
        ).order_by('-published_at').first()
        context['next_article'] = Article.objects.filter(
            status='published',
            published_at__gt=self.object.published_at
        ).order_by('published_at').first()
        
        context['categories'] = Category.objects.annotate(article_count=Count('articles'))
        context['tags'] = Tag.objects.annotate(article_count=Count('articles'))[:20]
        context['search_form'] = SearchForm()
        return context


# ==================== 分类和标签视图 ====================

class CategoryDetailView(DetailView):
    """分类详情视图"""
    model = Category
    template_name = 'blog/category_detail.html'
    slug_url_kwarg = 'slug'
    context_object_name = 'category'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        articles = self.object.articles.filter(status='published').select_related('author', 'category').prefetch_related('tags')
        paginator = Paginator(articles, 10)
        page = self.request.GET.get('page')
        context['articles'] = paginator.get_page(page)
        context['categories'] = Category.objects.annotate(article_count=Count('articles'))
        context['tags'] = Tag.objects.annotate(article_count=Count('articles'))[:20]
        context['search_form'] = SearchForm()
        return context


class TagDetailView(DetailView):
    """标签详情视图"""
    model = Tag
    template_name = 'blog/tag_detail.html'
    slug_url_kwarg = 'slug'
    context_object_name = 'tag'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        articles = self.object.articles.filter(status='published').select_related('author', 'category').prefetch_related('tags')
        paginator = Paginator(articles, 10)
        page = self.request.GET.get('page')
        context['articles'] = paginator.get_page(page)
        context['categories'] = Category.objects.annotate(article_count=Count('articles'))
        context['tags'] = Tag.objects.annotate(article_count=Count('articles'))[:20]
        context['search_form'] = SearchForm()
        return context


# ==================== 搜索视图 ====================

class SearchView(ListView):
    """搜索视图"""
    model = Article
    template_name = 'blog/search_results.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        query = self.request.GET.get('q', '').strip()
        if query:
            return Article.objects.filter(
                Q(title__icontains=query) |
                Q(content__icontains=query) |
                Q(excerpt__icontains=query),
                status='published'
            ).select_related('author', 'category').prefetch_related('tags')
        # 搜索为空时返回全部已发布文章
        return Article.objects.filter(status='published').select_related('author', 'category').prefetch_related('tags')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        context['categories'] = Category.objects.annotate(article_count=Count('articles'))
        context['tags'] = Tag.objects.annotate(article_count=Count('articles'))[:20]
        context['search_form'] = SearchForm(initial={'q': self.request.GET.get('q', '')})
        return context


# ==================== 用户认证视图 ====================

class RegisterView(CreateView):
    """用户注册视图"""
    model = User
    form_class = UserRegisterForm
    template_name = 'blog/register.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.annotate(article_count=Count('articles'))
        context['search_form'] = SearchForm()
        return context


# ==================== 文章管理视图 (管理员) ====================

class ArticleCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    """创建文章视图"""
    model = Article
    form_class = ArticleForm
    template_name = 'blog/article_form.html'

    def test_func(self):
        return self.request.user.can_publish_article()

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.annotate(article_count=Count('articles'))
        context['search_form'] = SearchForm()
        context['action'] = 'create'
        return context


class ArticleUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """更新文章视图"""
    model = Article
    form_class = ArticleForm
    template_name = 'blog/article_form.html'
    slug_url_kwarg = 'slug'

    def test_func(self):
        article = self.get_object()
        return self.request.user.can_publish_article() and article.author == self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.annotate(article_count=Count('articles'))
        context['search_form'] = SearchForm()
        context['action'] = 'update'
        return context


class ArticleDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """删除文章视图"""
    model = Article
    template_name = 'blog/article_confirm_delete.html'
    slug_url_kwarg = 'slug'
    success_url = reverse_lazy('home')

    def test_func(self):
        article = self.get_object()
        return self.request.user.can_publish_article() and article.author == self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.annotate(article_count=Count('articles'))
        context['search_form'] = SearchForm()
        return context


# ==================== 评论视图 ====================

class CommentCreateView(LoginRequiredMixin, CreateView):
    """创建评论视图"""
    model = Comment
    form_class = CommentForm
    template_name = 'blog/comment_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        form.instance.article = get_object_or_404(Article, slug=self.kwargs['slug'], status='published')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('article_detail', kwargs={'slug': self.kwargs['slug']})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['article'] = get_object_or_404(Article, slug=self.kwargs['slug'], status='published')
        context['categories'] = Category.objects.annotate(article_count=Count('articles'))
        context['search_form'] = SearchForm()
        return context


@login_required
def reply_comment(request, slug, comment_id):
    """回复评论"""
    article = get_object_or_404(Article, slug=slug, status='published')
    parent_comment = get_object_or_404(Comment, id=comment_id, article=article)
    
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.article = article
            comment.parent = parent_comment
            comment.save()
            return redirect('article_detail', slug=slug)
    else:
        form = CommentForm()
    
    return render(request, 'blog/reply_form.html', {
        'form': form,
        'article': article,
        'parent_comment': parent_comment,
        'categories': Category.objects.annotate(article_count=Count('articles')),
        'search_form': SearchForm()
    })
