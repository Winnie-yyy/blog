from django.urls import path
from . import views

app_name = 'articles'

urlpatterns = [
    # 文章列表和详情
    path('', views.ArticleListView.as_view(), name='article_list'),
    path('user/', views.UserArticleListView.as_view(), name='user_articles'),
    path('drafts/', views.DraftListView.as_view(), name='draft_list'),
    path('<int:year>/<int:month>/<int:day>/<slug:slug>/',
         views.ArticleDetailView.as_view(), name='article_detail'),

    # 文章CRUD
    path('create/', views.ArticleCreateView.as_view(), name='article_create'),
    path('<int:pk>/update/', views.ArticleUpdateView.as_view(), name='article_update'),
    path('<int:pk>/delete/', views.ArticleDeleteView.as_view(), name='article_delete'),

    # 点赞和评论
    path('<int:pk>/like/', views.like_article, name='like_article'),
    path('<int:pk>/comment/', views.add_comment, name='add_comment'),
    path('comment/<int:pk>/delete/', views.delete_comment, name='delete_comment'),
]