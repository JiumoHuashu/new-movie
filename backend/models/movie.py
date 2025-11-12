"""
电影相关模型
"""
from django.db import models


class Genre(models.Model):
    """电影类型"""
    name = models.CharField(max_length=50, unique=True, verbose_name='类型名称')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'genres'
        verbose_name = '电影类型'
        verbose_name_plural = '电影类型'

    def __str__(self):
        return self.name


class Movie(models.Model):
    """电影信息"""
    movie_id = models.IntegerField(unique=True, verbose_name='电影ID')
    title = models.CharField(max_length=200, verbose_name='电影标题')
    release_date = models.CharField(max_length=50, blank=True, null=True, verbose_name='发布日期')
    video_release_date = models.CharField(max_length=50, blank=True, null=True)
    imdb_url = models.URLField(blank=True, null=True)
    genres = models.ManyToManyField(Genre, related_name='movies', verbose_name='类型')
    poster_url = models.URLField(blank=True, null=True, verbose_name='海报URL')
    description = models.TextField(blank=True, null=True, verbose_name='简介')
    average_rating = models.FloatField(default=0.0, verbose_name='平均评分')
    rating_count = models.IntegerField(default=0, verbose_name='评分数量')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'movies'
        verbose_name = '电影'
        verbose_name_plural = '电影'
        ordering = ['-average_rating', '-rating_count']

    def __str__(self):
        return self.title



