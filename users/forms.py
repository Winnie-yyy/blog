# users/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User  # 导入自定义用户模型


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label='邮箱',
        help_text='请输入有效的邮箱地址',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'example@domain.com'
        })
    )

    class Meta:
        model = User  # 使用自定义用户模型
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user