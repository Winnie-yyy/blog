from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q, Count
from django.urls import reverse_lazy
from django.contrib import messages
from django.core.paginator import Paginator
from taggit.models import Tag

from users.models import User
from .models import Article, Like, Comment
from .forms import ArticleForm, CommentForm


class ArticleListView(ListView):
    model = Article
    template_name = 'articles/article_list.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        queryset = Article.objects.filter(status='published')

        # 搜索功能
        search_query = self.request.GET.get('q')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(content__icontains=search_query) |
                Q(summary__icontains=search_query) |
                Q(tags__name__in=[search_query])
            ).distinct()

        # 标签过滤
        tag = self.request.GET.get('tag')
        if tag:
            queryset = queryset.filter(tags__name__in=[tag])

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '')
        return context


class UserArticleListView(LoginRequiredMixin, ListView):
    model = Article
    template_name = 'articles/user_articles.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        return Article.objects.filter(author=self.request.user).order_by('-created')


class DraftListView(LoginRequiredMixin, ListView):
    model = Article
    template_name = 'articles/draft_list.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        return Article.objects.filter(
            author=self.request.user,
            status='draft'
        ).order_by('-created')


class ArticleDetailView(DetailView):
    model = Article
    template_name = 'articles/article_detail.html'
    context_object_name = 'article'

    def get_queryset(self):
        # 作者可以查看自己的草稿，其他用户只能查看已发布文章
        queryset = Article.objects.all()
        if not self.request.user.is_authenticated:
            queryset = queryset.filter(status='published')
        elif not self.request.user == self.get_object().author:
            queryset = queryset.filter(status='published')
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        context['comments'] = self.object.comments.filter(active=True, parent=None)

        # 检查用户是否已经点赞
        if self.request.user.is_authenticated:
            context['has_liked'] = Like.objects.filter(
                user=self.request.user,
                article=self.object
            ).exists()
        else:
            context['has_liked'] = False

        return context

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        self.object.increment_views()
        return response


class ArticleCreateView(LoginRequiredMixin, CreateView):
    model = Article
    form_class = ArticleForm
    template_name = 'articles/article_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, '文章创建成功！')
        return super().form_valid(form)


class ArticleUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Article
    form_class = ArticleForm
    template_name = 'articles/article_form.html'

    def form_valid(self, form):
        messages.success(self.request, '文章更新成功！')
        return super().form_valid(form)

    def test_func(self):
        article = self.get_object()
        return self.request.user == article.author


class ArticleDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Article
    template_name = 'articles/article_confirm_delete.html'
    success_url = reverse_lazy('articles:article_list')

    def test_func(self):
        article = self.get_object()
        return self.request.user == article.author


@login_required
def like_article(request, pk):
    article = get_object_or_404(Article, pk=pk)

    if request.method == 'POST':
        like, created = Like.objects.get_or_create(
            user=request.user,
            article=article
        )

        if created:
            article.likes_count += 1
            article.save()
            return JsonResponse({
                'status': 'success',
                'message': '点赞成功',
                'likes_count': article.likes_count
            })
        else:
            # 取消点赞
            like.delete()
            article.likes_count -= 1
            article.save()
            return JsonResponse({
                'status': 'success',
                'message': '取消点赞',
                'likes_count': article.likes_count
            })

    return JsonResponse({'status': 'error', 'message': '无效请求'})


@login_required
def add_comment(request, pk):
    article = get_object_or_404(Article, pk=pk)

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.article = article
            comment.user = request.user

            # 处理回复
            parent_id = request.POST.get('parent_id')
            if parent_id:
                parent_comment = get_object_or_404(Comment, id=parent_id)
                comment.parent = parent_comment

            comment.save()

            # 更新文章评论数
            article.comments_count += 1
            article.save()

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'status': 'success',
                    'message': '评论成功',
                    'comment_id': comment.id
                })

            messages.success(request, '评论成功！')
            return redirect(article.get_absolute_url())

    return redirect(article.get_absolute_url())


@login_required
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)

    if request.user == comment.user or request.user == comment.article.author:
        article = comment.article
        comment.delete()

        # 更新文章评论数
        article.comments_count -= 1
        article.save()

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'message': '评论删除成功'
            })

        messages.success(request, '评论删除成功！')

    return redirect(comment.article.get_absolute_url())


class ArticleListView(ListView):
    model = Article
    template_name = 'articles/article_list.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        queryset = Article.objects.filter(status='published')

        # 搜索功能
        search_query = self.request.GET.get('q')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(content__icontains=search_query) |
                Q(summary__icontains=search_query) |
                Q(tags__name__in=[search_query])
            ).distinct()

        # 标签过滤
        tag = self.request.GET.get('tag')
        if tag:
            queryset = queryset.filter(tags__name__in=[tag])

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '')

        # 侧边栏数据
        context['popular_tags'] = Tag.objects.annotate(
            num_times=Count('taggit_taggeditem_items')
        ).order_by('-num_times')[:10]

        context['popular_articles'] = Article.objects.filter(
            status='published'
        ).order_by('-views')[:5]

        context['total_articles'] = Article.objects.filter(status='published').count()
        context['total_comments'] = Comment.objects.filter(active=True).count()
        context['total_users'] = User.objects.count()

        return context