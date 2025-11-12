"""
评分和收藏相关模型
"""
from django.db import models
from django.contrib.auth.models import User
from .movie import Movie


class Rating(models.Model):
    """用户评分"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='ratings')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], verbose_name='评分')
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name='评分时间')
    
    class Meta:
        db_table = 'ratings'
        verbose_name = '评分'
        verbose_name_plural = '评分'
        unique_together = ['user', 'movie']
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user.username} - {self.movie.title}: {self.rating}"


class Favorite(models.Model):
    """用户收藏"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='favorites')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='收藏时间')
    
    class Meta:
        db_table = 'favorites'
        verbose_name = '收藏'
        verbose_name_plural = '收藏'
        unique_together = ['user', 'movie']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} 收藏了 {self.movie.title}"



