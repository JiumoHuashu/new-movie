"""
API视图
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authentication import SessionAuthentication
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Q, Count, Avg
from django.core.cache import cache
from django.conf import settings
from ..models.movie import Movie, Genre
from ..models.user import UserProfile
from ..models.rating import Rating, Favorite
from .serializers import (
    MovieSerializer, GenreSerializer, UserSerializer,
    UserProfileSerializer, RatingSerializer, FavoriteSerializer,
    RegisterSerializer
)
from ..utils.hdfs_client import HDFSClient
from ..recommend.tasks import calculate_recommendations


class MovieViewSet(viewsets.ReadOnlyModelViewSet):
    """电影视图集"""
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Movie.objects.all()
        
        # 搜索
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(title__icontains=search)
        
        # 类型筛选
        genre = self.request.query_params.get('genre', None)
        if genre:
            queryset = queryset.filter(genres__name=genre)
        
        # 评分筛选
        min_rating = self.request.query_params.get('min_rating', None)
        if min_rating:
            queryset = queryset.filter(average_rating__gte=float(min_rating))
        
        return queryset.distinct()

    @action(detail=True, methods=['get'])
    def similar(self, request, pk=None):
        """获取相似电影推荐"""
        movie = self.get_object()
        # 基于类型的简单相似推荐
        similar_movies = Movie.objects.filter(
            genres__in=movie.genres.all()
        ).exclude(id=movie.id).distinct()[:10]
        serializer = self.get_serializer(similar_movies, many=True)
        return Response(serializer.data)


class GenreViewSet(viewsets.ReadOnlyModelViewSet):
    """类型视图集"""
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [AllowAny]


class RatingViewSet(viewsets.ModelViewSet):
    """评分视图集"""
    serializer_class = RatingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Rating.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        rating = serializer.save(user=self.request.user)
        # 更新电影平均评分
        movie = rating.movie
        ratings = Rating.objects.filter(movie=movie)
        movie.average_rating = ratings.aggregate(Avg('rating'))['rating__avg'] or 0.0
        movie.rating_count = ratings.count()
        movie.save()
        
        # 同步到HDFS
        try:
            hdfs_client = HDFSClient()
            hdfs_client.save_rating(rating)
        except Exception as e:
            print(f"Failed to save rating to HDFS: {e}")


class FavoriteViewSet(viewsets.ModelViewSet):
    """收藏视图集"""
    serializer_class = FavoriteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        favorite = serializer.save(user=self.request.user)
        # 同步到HDFS
        try:
            hdfs_client = HDFSClient()
            hdfs_client.save_favorite(favorite)
        except Exception as e:
            print(f"Failed to save favorite to HDFS: {e}")

    def destroy(self, request, *args, **kwargs):
        favorite = self.get_object()
        # 从HDFS删除（可选）
        return super().destroy(request, *args, **kwargs)


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """用户注册"""
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response({
            'message': '注册成功',
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """用户登录"""
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response(
            {'error': '用户名和密码不能为空'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = authenticate(request, username=username, password=password)
    if user:
        login(request, user)
        return Response({
            'message': '登录成功',
            'user': UserSerializer(user).data
        })
    return Response(
        {'error': '用户名或密码错误'},
        status=status.HTTP_401_UNAUTHORIZED
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """用户退出"""
    logout(request)
    return Response({'message': '退出成功'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    """获取用户信息"""
    try:
        profile = request.user.profile
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)
    except UserProfile.DoesNotExist:
        return Response(
            {'error': '用户信息不存在'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def recommendations(request):
    """获取推荐结果"""
    user = request.user
    recommend_type = request.query_params.get('type', 'personalized')  # personalized 或 popular
    
    cache_key = f'recommendations_{user.id}_{recommend_type}'
    cached_result = cache.get(cache_key)
    
    if cached_result:
        return Response(cached_result)
    
    # 从数据库获取推荐结果
    from ..recommend.models import Recommendation
    
    if recommend_type == 'popular':
        # 热门推荐
        recommendations = Recommendation.objects.filter(
            recommend_type='popular'
        ).order_by('-score')[:20]
    else:
        # 个性化推荐
        try:
            profile = user.profile
            recommendations = Recommendation.objects.filter(
                user_id=profile.user_id,
                recommend_type='personalized'
            ).order_by('-score')[:20]
        except UserProfile.DoesNotExist:
            # 如果没有用户信息，返回热门推荐
            recommendations = Recommendation.objects.filter(
                recommend_type='popular'
            ).order_by('-score')[:20]
    
    movie_ids = [r.movie_id for r in recommendations]
    movies = Movie.objects.filter(movie_id__in=movie_ids)
    # 保持推荐顺序
    movie_dict = {m.movie_id: m for m in movies}
    ordered_movies = [movie_dict[mid] for mid in movie_ids if mid in movie_dict]
    
    serializer = MovieSerializer(ordered_movies, many=True, context={'request': request})
    result = {
        'type': recommend_type,
        'movies': serializer.data
    }
    
    # 缓存结果
    cache.set(cache_key, result, settings.RECOMMENDATION_CACHE_TIME)
    
    return Response(result)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def trigger_recommendation(request):
    """手动触发推荐算法重新计算"""
    try:
        # 异步执行推荐计算
        calculate_recommendations.delay()
        return Response({
            'message': '推荐算法计算任务已启动，请稍后查看结果'
        })
    except Exception as e:
        return Response(
            {'error': f'启动推荐算法失败: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def statistics(request):
    """系统统计信息"""
    stats = {
        'total_users': User.objects.count(),
        'total_movies': Movie.objects.count(),
        'total_ratings': Rating.objects.count(),
        'total_favorites': Favorite.objects.count(),
        'avg_rating': Rating.objects.aggregate(Avg('rating'))['rating__avg'] or 0.0,
    }
    return Response(stats)

