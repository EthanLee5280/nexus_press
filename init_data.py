import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nexus_press.settings')
django.setup()

from blog.models import Category, Tag, Article
from django.contrib.auth.models import User

admin = User.objects.get(username='admin')

tech, _ = Category.objects.get_or_create(name='技术')
life, _ = Category.objects.get_or_create(name='生活')

django_tag, _ = Tag.objects.get_or_create(name='Django')
python_tag, _ = Tag.objects.get_or_create(name='Python')
web_tag, _ = Tag.objects.get_or_create(name='Web开发')

article1, created = Article.objects.get_or_create(
    title='Django入门教程',
    defaults={
        'content': 'Django是一个高级Python Web框架，鼓励快速开发和简洁实用的设计。由经验丰富的开发者构建，它解决了Web开发中的许多麻烦，因此您可以专注于编写应用程序，而无需重新发明轮子。它是免费和开源的。',
        'author': admin,
        'category': tech
    }
)
if created:
    article1.tags.add(django_tag, python_tag)

article2, created = Article.objects.get_or_create(
    title='Python编程最佳实践',
    defaults={
        'content': 'Python是一种解释型、交互式、面向对象的编程语言。它包含模块、异常、动态类型、非常高级的动态数据类型和类。Python结合了非凡的功能和非常清晰的语法。',
        'author': admin,
        'category': tech
    }
)
if created:
    article2.tags.add(python_tag)

article3, created = Article.objects.get_or_create(
    title='Web开发趋势2024',
    defaults={
        'content': '2024年Web开发领域将继续看到人工智能和机器学习的深度集成，以及更强大的前端框架。服务端渲染(SSR)和静态站点生成(SSG)将继续流行。',
        'author': admin,
        'category': tech
    }
)
if created:
    article3.tags.add(web_tag, python_tag)

print('示例数据创建成功！')
