from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Article, Comment, Category, Tag


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label='邮箱')

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
        labels = {
            'username': '用户名',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].label = '密码'
        self.fields['password2'].label = '确认密码'


class ArticleForm(forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        label='分类',
        empty_label='请选择分类'
    )
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        required=False,
        label='标签',
        widget=forms.SelectMultiple(attrs={'class': 'form-control'})
    )
    new_tags = forms.CharField(
        required=False,
        label='新标签（用逗号分隔）',
        help_text='输入新标签，用逗号分隔'
    )

    class Meta:
        model = Article
        fields = ['title', 'content', 'category', 'tags', 'is_published']
        labels = {
            'title': '标题',
            'content': '内容',
            'is_published': '发布文章',
        }
        widgets = {
            'content': forms.Textarea(attrs={'rows': 10}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        labels = {
            'content': '评论内容',
        }
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': '写下你的评论...'}),
        }


class SearchForm(forms.Form):
    query = forms.CharField(
        max_length=200,
        required=False,
        label='搜索',
        widget=forms.TextInput(attrs={'placeholder': '搜索文章...', 'class': 'form-control'})
    )
