from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # 首页
    path('', views.HomeView.as_view(), name='home'),
    
    # 文章 - 注意顺序：具体路径在前，带参数路径在后
    path('articles/', views.ArticleListView.as_view(), name='article_list'),
    path('article/create/', views.ArticleCreateView.as_view(), name='article_create'),
    path('article/<slug:slug>/update/', views.ArticleUpdateView.as_view(), name='article_update'),
    path('article/<slug:slug>/delete/', views.ArticleDeleteView.as_view(), name='article_delete'),
    path('article/<slug:slug>/comment/', views.CommentCreateView.as_view(), name='comment_create'),
    path('article/<slug:slug>/comment/<int:comment_id>/reply/', views.reply_comment, name='comment_reply'),
    path('article/<slug:slug>/', views.ArticleDetailView.as_view(), name='article_detail'),
    
    # 分类和标签
    path('category/<slug:slug>/', views.CategoryDetailView.as_view(), name='category_detail'),
    path('tag/<slug:slug>/', views.TagDetailView.as_view(), name='tag_detail'),
    
    # 搜索
    path('search/', views.SearchView.as_view(), name='search'),
    
    # 用户认证
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='blog/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
