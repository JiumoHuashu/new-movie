"""
Celery任务：推荐算法计算
"""
from celery import shared_task
from django.core.cache import cache
from django.conf import settings
from utils.spark_client import SparkClient
from utils.hdfs_client import HDFSClient
from .models import Recommendation
from ..models.movie import Movie
from ..models.user import UserProfile
import json
import os


@shared_task
def calculate_recommendations():
    """计算推荐结果（Celery任务）"""
    try:
        print("Starting recommendation calculation...")
        
        # 使用Spark提交推荐脚本
        spark_client = SparkClient()
        script_path = '/app/backend/recommend/recommend_script.py'
        
        # 如果脚本不存在，使用Python直接运行
        if not os.path.exists(script_path):
            # 在Docker容器中，可能需要不同的路径
            script_path = os.path.join(os.path.dirname(__file__), 'recommend_script.py')
        
        result = spark_client.submit_job(script_path)
        
        if not result['success']:
            print(f"Spark job failed: {result['stderr']}")
            return {'status': 'error', 'message': result['stderr']}
        
        # 从HDFS读取推荐结果并保存到MySQL
        hdfs_client = HDFSClient()
        
        # 读取热门推荐
        try:
            # 这里简化处理，直接从数据库重新计算
            # 实际应该从HDFS读取JSON文件
            pass
        except Exception as e:
            print(f"Error reading from HDFS: {e}")
        
        # 从数据库重新计算推荐（简化版本）
        from django.db.models import Count, Avg
        from ..models.rating import Rating
        
        # 清除旧推荐
        Recommendation.objects.all().delete()
        
        # 热门推荐
        popular_ratings = Rating.objects.values('movie_id') \
            .annotate(
                rating_count=Count('id'),
                avg_rating=Avg('rating')
            ) \
            .filter(rating_count__gte=10) \
            .order_by('-rating_count', '-avg_rating')[:50]
        
        for item in popular_ratings:
            Recommendation.objects.create(
                movie_id=item['movie_id'],
                score=float(item['avg_rating'] * item['rating_count']),
                recommend_type='popular'
            )
        
        # 个性化推荐（简化版：基于用户评分历史）
        users = UserProfile.objects.all()
        for profile in users:
            user_ratings = Rating.objects.filter(user=profile.user).values_list('movie_id', flat=True)
            if not user_ratings:
                continue
            
            # 找到评分过相同电影的其他用户
            similar_users = Rating.objects.filter(
                movie_id__in=user_ratings
            ).exclude(user=profile.user).values_list('user_id', flat=True).distinct()
            
            # 这些用户还评分了哪些电影
            recommended_movies = Rating.objects.filter(
                user_id__in=similar_users
            ).exclude(movie_id__in=user_ratings) \
             .values('movie_id') \
             .annotate(score=Count('id') * Avg('rating')) \
             .order_by('-score')[:20]
            
            for item in recommended_movies:
                Recommendation.objects.create(
                    user_id=profile.user_id,
                    movie_id=item['movie_id'],
                    score=float(item['score']),
                    recommend_type='personalized'
                )
        
        # 清除缓存
        cache.clear()
        
        print("Recommendation calculation completed")
        return {'status': 'success', 'message': '推荐计算完成'}
        
    except Exception as e:
        print(f"Error in calculate_recommendations: {e}")
        import traceback
        traceback.print_exc()
        return {'status': 'error', 'message': str(e)}

