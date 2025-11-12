"""
用户相关模型
"""
from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    """用户扩展信息"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    user_id = models.IntegerField(unique=True, verbose_name='用户ID')
    age = models.IntegerField(blank=True, null=True, verbose_name='年龄')
    gender = models.CharField(max_length=10, blank=True, null=True, verbose_name='性别')
    occupation = models.CharField(max_length=50, blank=True, null=True, verbose_name='职业')
    zip_code = models.CharField(max_length=10, blank=True, null=True, verbose_name='邮编')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_profiles'
        verbose_name = '用户信息'
        verbose_name_plural = '用户信息'

    def __str__(self):
        return f"{self.user.username} (ID: {self.user_id})"



