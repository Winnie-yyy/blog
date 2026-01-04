from django.contrib import admin
from .models import Article, Like, Comment


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'status', 'publish', 'views', 'likes_count', 'comments_count')
    list_filter = ('status', 'created', 'publish', 'author')
    search_fields = ('title', 'content', 'summary')
    prepopulated_fields = {'slug': ('title',)}
    raw_id_fields = ('author',)
    date_hierarchy = 'publish'
    ordering = ('-publish',)


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'article', 'created')
    list_filter = ('created',)
    search_fields = ('user__username', 'article__title')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'article', 'content_preview', 'created', 'active')
    list_filter = ('active', 'created', 'updated')
    search_fields = ('user__username', 'article__title', 'content')

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content

    content_preview.short_description = '评论内容'
