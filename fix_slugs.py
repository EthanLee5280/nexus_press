#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nexus_press.settings')
django.setup()

from blog.models import Article, Category, Tag

print("检查并修复空的slug...")

# 修复文章
for article in Article.objects.all():
    if not article.slug:
        print(f"修复文章: {article.title}")
        article.save()  # 会触发自动生成slug
        print(f"  -> 新slug: {article.slug}")

# 修复分类
for category in Category.objects.all():
    if not category.slug:
        print(f"修复分类: {category.name}")
        category.save()
        print(f"  -> 新slug: {category.slug}")

# 修复标签
for tag in Tag.objects.all():
    if not tag.slug:
        print(f"修复标签: {tag.name}")
        tag.save()
        print(f"  -> 新slug: {tag.slug}")

print("修复完成！")
