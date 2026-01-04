from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.urls import reverse_lazy
from users.forms import CustomUserCreationForm


# 用户注册视图
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '注册成功！请登录。')
            return redirect('login')
    else:
        form = CustomUserCreationForm()

    return render(request, 'users/register.html', {'form': form})


# 自定义登录视图（如果需要自定义逻辑）
class CustomLoginView(LoginView):
    """
    自定义登录视图
    继承自Django的LoginView，可以添加额外功能
    """
    template_name = 'users/login.html'
    redirect_authenticated_user = True  # 如果用户已经登录，重定向到首页

    def get_success_url(self):
        """
        登录成功后重定向的URL
        优先使用next参数，否则使用默认设置
        """
        next_url = self.request.GET.get('next')
        if next_url:
            return next_url
        return reverse_lazy('articles:article_list')

    def form_valid(self, form):
        """
        表单验证成功后执行
        可以在这里添加自定义逻辑
        """
        messages.success(
            self.request,
            f'欢迎回来，{form.get_user().username}！',
            extra_tags='success'
        )
        return super().form_valid(form)


# 用户个人资料视图
@login_required
def profile(request):
    """
    用户个人资料页面
    """
    user = request.user
    context = {
        'user': user,
        'article_count': user.articles.count() if hasattr(user, 'articles') else 0,
        'comment_count': user.comments.count() if hasattr(user, 'comments') else 0,
    }
    return render(request, 'users/profile.html', context)

# 编辑个人资料视图
@login_required
def edit_profile(request):
    """
    编辑个人资料视图
    """
    if request.method == 'POST':
        # 这里可以添加自定义的用户资料表单
        username = request.POST.get('username')
        email = request.POST.get('email')

        if username and username != request.user.username:
            # 检查用户名是否已存在
            from django.contrib.auth.models import User
            if User.objects.filter(username=username).exists():
                messages.error(request, '用户名已存在！', extra_tags='danger')
            else:
                request.user.username = username
                messages.success(request, '用户名修改成功！', extra_tags='success')

        if email:
            request.user.email = email
            messages.success(request, '邮箱修改成功！', extra_tags='success')

        request.user.save()
        return redirect('profile')

    return render(request, 'users/edit_profile.html')


# 用户文章列表视图
@login_required
def my_articles(request):
    """
    用户文章列表
    """
    articles = request.user.articles.all() if hasattr(request.user, 'articles') else []
    return render(request, 'articles/user_articles.html', {'articles': articles})

def home(request):
    return None