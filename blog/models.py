import re
import time
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.urls import reverse
from django.utils.text import slugify


def generate_slug(title, model_class, instance_pk=None):
    """生成唯一的slug，支持中文转拼音风格"""
    # 先尝试标准slugify
    base_slug = slugify(title)

    # 如果slugify结果为空（如全是中文），使用自定义转换
    if not base_slug:
        # 将中文标题转换为拼音首字母或时间戳
        # 移除特殊字符，保留中文、英文、数字
        cleaned = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s]', '', title)
        if cleaned:
            # 使用标题的哈希值作为slug的一部分
            import hashlib
            hash_obj = hashlib.md5(title.encode('utf-8'))
            base_slug = f"post-{hash_obj.hexdigest()[:8]}"
        else:
            base_slug = f"post-{int(time.time())}"

    # 确保slug唯一
    slug = base_slug
    counter = 1
    queryset = model_class.objects.filter(slug=slug)
    if instance_pk:
        queryset = queryset.exclude(pk=instance_pk)

    while queryset.exists():
        slug = f"{base_slug}-{counter}"
        counter += 1
        queryset = model_class.objects.filter(slug=slug)
        if instance_pk:
            queryset = queryset.exclude(pk=instance_pk)

    return slug


class User(AbstractUser):
    """自定义用户模型"""
    is_admin = models.BooleanField(default=False, verbose_name='是否管理员')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='头像')
    bio = models.TextField(max_length=500, blank=True, verbose_name='简介')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.username

    def can_publish_article(self):
        """检查用户是否可以发布文章"""
        return self.is_staff or self.is_superuser or self.is_admin


class Category(models.Model):
    """文章分类"""
    name = models.CharField(max_length=100, verbose_name='分类名称')
    slug = models.SlugField(max_length=100, unique=True, blank=True, verbose_name='URL别名')
    description = models.TextField(blank=True, verbose_name='描述')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '分类'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_slug(self.name, Category, self.pk)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('category_detail', kwargs={'slug': self.slug})


class Tag(models.Model):
    """文章标签"""
    name = models.CharField(max_length=50, verbose_name='标签名称')
    slug = models.SlugField(max_length=50, unique=True, blank=True, verbose_name='URL别名')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '标签'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_slug(self.name, Tag, self.pk)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('tag_detail', kwargs={'slug': self.slug})


class Article(models.Model):
    """文章模型"""
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('published', '已发布'),
    ]

    title = models.CharField(max_length=200, verbose_name='标题')
    slug = models.SlugField(max_length=200, unique=True, blank=True, verbose_name='URL别名')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='articles', verbose_name='作者')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='articles', verbose_name='分类')
    tags = models.ManyToManyField(Tag, blank=True, related_name='articles', verbose_name='标签')
    content = models.TextField(verbose_name='内容')
    excerpt = models.TextField(max_length=500, blank=True, verbose_name='摘要')
    cover_image = models.ImageField(upload_to='articles/covers/', blank=True, null=True, verbose_name='封面图')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft', verbose_name='状态')
    views = models.PositiveIntegerField(default=0, verbose_name='阅读量')
    is_top = models.BooleanField(default=False, verbose_name='置顶')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    published_at = models.DateTimeField(null=True, blank=True, verbose_name='发布时间')

    class Meta:
        verbose_name = '文章'
        verbose_name_plural = verbose_name
        ordering = ['-is_top', '-published_at', '-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        # 生成slug
        if not self.slug:
            self.slug = generate_slug(self.title, Article, self.pk)

        if not self.excerpt:
            self.excerpt = self.content[:200] + '...' if len(self.content) > 200 else self.content
        if self.status == 'published' and not self.published_at:
            from django.utils import timezone
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('article_detail', kwargs={'slug': self.slug})

    def increase_views(self):
        """增加阅读量"""
        self.views += 1
        self.save(update_fields=['views'])


class Comment(models.Model):
    """评论模型"""
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments', verbose_name='文章')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments', verbose_name='作者')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies', verbose_name='父评论')
    content = models.TextField(verbose_name='内容')
    is_approved = models.BooleanField(default=True, verbose_name='是否通过审核')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '评论'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.author.username}: {self.content[:50]}'

    def get_absolute_url(self):
        return f"{self.article.get_absolute_url()}#comment-{self.id}"
