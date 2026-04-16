#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nexus_press.settings')
django.setup()

from blog.models import Article
import time

# 修复所有slug为空的文章
empty_slug_articles = Article.objects.filter(slug='')
print(f"找到 {empty_slug_articles.count()} 篇slug为空的文章")

for article in empty_slug_articles:
    # 生成新的slug
    from django.utils.text import slugify
    base_slug = slugify(article.title)
    if not base_slug:
        base_slug = f"article-{int(time.time())}-{article.id}"

    # 确保唯一
    counter = 1
    original_slug = base_slug
    while Article.objects.filter(slug=base_slug).exclude(pk=article.pk).exists():
        base_slug = f"{original_slug}-{counter}"
        counter += 1

    article.slug = base_slug
    article.save()
    print(f"修复文章: {article.title} -> slug: {article.slug}")

print("修复完成！")
