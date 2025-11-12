"""
推荐结果模型
"""
from django.db import models


class Recommendation(models.Model):
    """推荐结果"""
    RECOMMEND_TYPES = [
        ('personalized', '个性化推荐'),
        ('popular', '热门推荐'),
    ]
    
    user_id = models.IntegerField(null=True, blank=True, verbose_name='用户ID')
    movie_id = models.IntegerField(verbose_name='电影ID')
    score = models.FloatField(verbose_name='推荐分数')
    recommend_type = models.CharField(max_length=20, choices=RECOMMEND_TYPES, verbose_name='推荐类型')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'recommendations'
        verbose_name = '推荐结果'
        verbose_name_plural = '推荐结果'
        unique_together = ['user_id', 'movie_id', 'recommend_type']
        ordering = ['-score']
        indexes = [
            models.Index(fields=['user_id', 'recommend_type']),
            models.Index(fields=['recommend_type', '-score']),
        ]
    
    def __str__(self):
        return f"User {self.user_id} - Movie {self.movie_id} ({self.recommend_type}): {self.score}"



