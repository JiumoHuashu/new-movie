"""
API路由配置
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'movies', views.MovieViewSet, basename='movie')
router.register(r'genres', views.GenreViewSet, basename='genre')
router.register(r'ratings', views.RatingViewSet, basename='rating')
router.register(r'favorites', views.FavoriteViewSet, basename='favorite')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/register/', views.register, name='register'),
    path('auth/login/', views.login_view, name='login'),
    path('auth/logout/', views.logout_view, name='logout'),
    path('auth/profile/', views.user_profile, name='user-profile'),
    path('recommendations/', views.recommendations, name='recommendations'),
    path('recommendations/trigger/', views.trigger_recommendation, name='trigger-recommendation'),
    path('statistics/', views.statistics, name='statistics'),
]



