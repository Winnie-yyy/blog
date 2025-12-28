from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    # 扩展用户模型
    avatar = models.ImageField(upload_to='avatars/', default='default-avatar.png')
    bio = models.TextField(max_length=500, blank=True)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=100, blank=True)

    # 社交媒体链接
    github = models.URLField(blank=True)
    twitter = models.URLField(blank=True)

    class Meta:
        db_table = 'users'

    def __str__(self):
        return self.username

