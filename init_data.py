#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nexus_press.settings')
django.setup()

from blog.models import User, Category, Tag, Article
from django.utils import timezone

# 获取或创建管理员
admin, _ = User.objects.get_or_create(
    username='admin',
    defaults={
        'email': 'admin@example.com',
        'is_admin': True,
        'is_staff': True,
        'is_superuser': True,
    }
)
if _:
    admin.set_password('admin123')
    admin.save()
    print('创建管理员: admin/admin123')

# 创建分类
tech, _ = Category.objects.get_or_create(name='技术', defaults={'slug': 'tech'})
life, _ = Category.objects.get_or_create(name='生活', defaults={'slug': 'life'})

# 创建标签
python_tag, _ = Tag.objects.get_or_create(name='Python', defaults={'slug': 'python'})
django_tag, _ = Tag.objects.get_or_create(name='Django', defaults={'slug': 'django'})
web_tag, _ = Tag.objects.get_or_create(name='Web开发', defaults={'slug': 'web'})

# 创建示例文章
articles_data = [
    {
        'title': 'Django入门指南：构建你的第一个Web应用',
        'content': '''Django是一个高级Python Web框架，它鼓励快速开发和简洁实用的设计。

为什么选择Django？

1. 快速开发：Django遵循开箱即用的原则，提供了大量内置功能
2. 安全性：内置防护常见安全漏洞
3. 可扩展性：从小型项目到大型网站都能胜任
4. 丰富的文档：官方文档详尽，社区活跃

开始你的第一个Django项目

首先安装Django：
pip install django

然后创建项目：
django-admin startproject myproject

这就是Django的魅力所在 - 简单、快速、高效！''',
        'is_top': True,
    },
    {
        'title': 'Python异步编程详解',
        'content': '''异步编程是现代Python开发中的重要概念。本文将深入探讨asyncio库的使用。

什么是异步编程？

异步编程允许程序在等待I/O操作时不阻塞主线程，从而提高程序的效率。

asyncio基础

import asyncio

async def hello():
    print('Hello')
    await asyncio.sleep(1)
    print('World')

asyncio.run(hello())

通过异步编程，我们可以同时处理多个任务，大大提升程序性能。''',
        'is_top': False,
    },
    {
        'title': 'Web开发最佳实践',
        'content': '''在Web开发中，遵循最佳实践可以帮助我们构建更好的应用。

1. 安全性
- 使用HTTPS
- 防止SQL注入
- XSS防护
- CSRF保护

2. 性能优化
- 数据库查询优化
- 使用缓存
- 静态文件CDN
- 代码压缩

3. 用户体验
- 响应式设计
- 快速加载
- 清晰的导航
- 良好的错误提示

遵循这些最佳实践，你的Web应用将更加出色！''',
        'is_top': False,
    },
]

for data in articles_data:
    article, created = Article.objects.get_or_create(
        title=data['title'],
        defaults={
            'author': admin,
            'category': tech,
            'content': data['content'],
            'status': 'published',
            'is_top': data['is_top'],
            'published_at': timezone.now(),
        }
    )
    if created:
        article.tags.add(python_tag, django_tag, web_tag)
        print(f'创建文章: {article.title}')
    else:
        print(f'文章已存在: {article.title}')

print('初始化完成！')
