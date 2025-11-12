"""
初始化数据管理命令
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
import os
import sys
import csv
import requests
import zipfile
from pathlib import Path

# 添加项目根目录到路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
sys.path.insert(0, BASE_DIR)

from models.movie import Movie, Genre
from models.user import UserProfile
from models.rating import Rating
from utils.hdfs_client import HDFSClient


class Command(BaseCommand):
    help = '初始化电影数据（下载MovieLens数据集并导入）'

    def add_arguments(self, parser):
        parser.add_argument(
            '--data-dir',
            type=str,
            default='/data',
            help='数据目录路径'
        )

    def handle(self, *args, **options):
        data_dir = options['data_dir']
        ml_dir = os.path.join(data_dir, 'ml-100k')
        
        # 下载数据集
        if not os.path.exists(ml_dir):
            self.stdout.write('下载MovieLens 100K数据集...')
            self.download_dataset(data_dir)
        
        # 导入数据
        self.stdout.write('导入电影数据...')
        self.import_movies(ml_dir)
        
        self.stdout.write('导入用户数据...')
        self.import_users(ml_dir)
        
        self.stdout.write('导入评分数据...')
        self.import_ratings(ml_dir)
        
        # 同步到HDFS
        self.stdout.write('同步数据到HDFS...')
        self.sync_to_hdfs(ml_dir)
        
        self.stdout.write(self.style.SUCCESS('数据初始化完成！'))

    def download_dataset(self, data_dir):
        """下载MovieLens数据集"""
        url = 'http://files.grouplens.org/datasets/movielens/ml-100k.zip'
        zip_path = os.path.join(data_dir, 'ml-100k.zip')
        
        os.makedirs(data_dir, exist_ok=True)
        
        if not os.path.exists(zip_path):
            self.stdout.write(f'正在下载 {url}...')
            response = requests.get(url, stream=True)
            response.raise_for_status()
            
            with open(zip_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
        
        # 解压
        self.stdout.write('解压数据集...')
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(data_dir)

    def import_movies(self, ml_dir):
        """导入电影数据"""
        movies_file = os.path.join(ml_dir, 'u.item')
        
        if not os.path.exists(movies_file):
            self.stdout.write(self.style.ERROR(f'文件不存在: {movies_file}'))
            return
        
        genre_names = [
            "unknown", "Action", "Adventure", "Animation", "Children's",
            "Comedy", "Crime", "Documentary", "Drama", "Fantasy",
            "Film-Noir", "Horror", "Musical", "Mystery", "Romance",
            "Sci-Fi", "Thriller", "War", "Western"
        ]
        
        # 创建类型
        genres = {}
        for name in genre_names:
            genre, _ = Genre.objects.get_or_create(name=name)
            genres[name] = genre
        
        # 导入电影
        with open(movies_file, 'r', encoding='latin-1') as f:
            for line in f:
                parts = line.strip().split('|')
                if len(parts) < 24:
                    continue
                
                movie_id = int(parts[0])
                title = parts[1]
                release_date = parts[2] if parts[2] else None
                video_release_date = parts[3] if parts[3] else None
                imdb_url = parts[4] if parts[4] else None
                
                # 解析类型（最后19个字段）
                movie_genres = []
                for i, genre_name in enumerate(genre_names):
                    if parts[5 + i] == '1':
                        movie_genres.append(genres[genre_name])
                
                movie, created = Movie.objects.get_or_create(
                    movie_id=movie_id,
                    defaults={
                        'title': title,
                        'release_date': release_date,
                        'video_release_date': video_release_date,
                        'imdb_url': imdb_url,
                    }
                )
                
                if created:
                    movie.genres.set(movie_genres)
                    self.stdout.write(f'导入电影: {title}')

    def import_users(self, ml_dir):
        """导入用户数据"""
        users_file = os.path.join(ml_dir, 'u.user')
        
        if not os.path.exists(users_file):
            return
        
        with open(users_file, 'r', encoding='latin-1') as f:
            for line in f:
                parts = line.strip().split('|')
                if len(parts) < 5:
                    continue
                
                user_id = int(parts[0])
                age = int(parts[1]) if parts[1] else None
                gender = parts[2] if parts[2] else None
                occupation = parts[3] if parts[3] else None
                zip_code = parts[4] if parts[4] else None
                
                # 创建Django用户
                username = f'user_{user_id}'
                user, created = User.objects.get_or_create(
                    username=username,
                    defaults={'email': f'{username}@example.com'}
                )
                
                if created:
                    user.set_password('password123')
                    user.save()
                
                # 创建用户信息
                UserProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'user_id': user_id,
                        'age': age,
                        'gender': gender,
                        'occupation': occupation,
                        'zip_code': zip_code,
                    }
                )

    def import_ratings(self, ml_dir):
        """导入评分数据"""
        ratings_file = os.path.join(ml_dir, 'u.data')
        
        if not os.path.exists(ratings_file):
            return
        
        count = 0
        with open(ratings_file, 'r', encoding='latin-1') as f:
            for line in f:
                parts = line.strip().split('\t')
                if len(parts) < 4:
                    continue
                
                user_id = int(parts[0])
                movie_id = int(parts[1])
                rating = int(parts[2])
                
                try:
                    profile = UserProfile.objects.get(user_id=user_id)
                    movie = Movie.objects.get(movie_id=movie_id)
                    
                    Rating.objects.get_or_create(
                        user=profile.user,
                        movie=movie,
                        defaults={'rating': rating}
                    )
                    count += 1
                    
                    if count % 1000 == 0:
                        self.stdout.write(f'已导入 {count} 条评分')
                except (UserProfile.DoesNotExist, Movie.DoesNotExist):
                    continue
        
        # 更新电影平均评分
        from django.db.models import Avg, Count
        for movie in Movie.objects.all():
            ratings = Rating.objects.filter(movie=movie)
            movie.average_rating = ratings.aggregate(Avg('rating'))['rating__avg'] or 0.0
            movie.rating_count = ratings.count()
            movie.save()

    def sync_to_hdfs(self, ml_dir):
        """同步数据到HDFS"""
        try:
            hdfs_client = HDFSClient()
            
            # 准备清洗后的数据
            ratings_file = os.path.join(ml_dir, 'u.data')
            if os.path.exists(ratings_file):
                # 转换为CSV格式
                csv_path = os.path.join(ml_dir, 'ratings.csv')
                with open(ratings_file, 'r') as infile, open(csv_path, 'w') as outfile:
                    outfile.write('user_id,movie_id,rating,timestamp\n')
                    for line in infile:
                        parts = line.strip().split('\t')
                        if len(parts) >= 4:
                            outfile.write(f"{parts[0]},{parts[1]},{parts[2]},{parts[3]}\n")
                
                # 上传到HDFS
                hdfs_path = '/user/movie/data/cleaned/ratings.csv'
                with open(csv_path, 'rb') as f:
                    hdfs_client.client.write(hdfs_path, f.read(), overwrite=True)
                
                self.stdout.write(f'数据已同步到HDFS: {hdfs_path}')
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'HDFS同步失败: {e}'))

