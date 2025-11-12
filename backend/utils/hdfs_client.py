"""
HDFS客户端工具类
"""
import os
from hdfs import InsecureClient
import json
from datetime import datetime


class HDFSClient:
    """HDFS操作客户端"""
    
    def __init__(self):
        # 从环境变量或设置中获取Hadoop NameNode地址
        try:
            from django.conf import settings
            namenode = getattr(settings, 'HADOOP_NAMENODE', 'localhost:9000')
        except:
            namenode = os.environ.get('HADOOP_NAMENODE', 'localhost:9000')
        
        # HDFS WebHDFS端口通常是9870，但实际数据访问是9000
        namenode_host = namenode.split(':')[0]
        hdfs_url = f'http://{namenode_host}:9870'
        try:
            self.client = InsecureClient(hdfs_url, user='root')
            self.base_path = '/user/movie/data'
            self._ensure_directories()
        except Exception as e:
            print(f"Warning: HDFS client initialization failed: {e}")
            self.client = None
    
    def _ensure_directories(self):
        """确保必要的目录存在"""
        if not self.client:
            return
        directories = [
            f'{self.base_path}/cleaned',
            f'{self.base_path}/ratings',
            f'{self.base_path}/favorites',
            f'{self.base_path}/recommendations',
        ]
        for directory in directories:
            try:
                self.client.makedirs(directory)
            except Exception:
                pass  # 目录可能已存在
    
    def save_rating(self, rating):
        """保存评分到HDFS"""
        if not self.client:
            return
        try:
            data = {
                'user_id': rating.user.profile.user_id if hasattr(rating.user, 'profile') else rating.user.id,
                'movie_id': rating.movie.movie_id,
                'rating': rating.rating,
                'timestamp': rating.timestamp.isoformat(),
            }
            file_path = f'{self.base_path}/ratings/rating_{rating.id}.json'
            self.client.write(file_path, json.dumps(data), overwrite=True)
        except Exception as e:
            print(f"Failed to save rating to HDFS: {e}")
    
    def save_favorite(self, favorite):
        """保存收藏到HDFS"""
        if not self.client:
            return
        try:
            data = {
                'user_id': favorite.user.profile.user_id if hasattr(favorite.user, 'profile') else favorite.user.id,
                'movie_id': favorite.movie.movie_id,
                'created_at': favorite.created_at.isoformat(),
            }
            file_path = f'{self.base_path}/favorites/favorite_{favorite.id}.json'
            self.client.write(file_path, json.dumps(data), overwrite=True)
        except Exception as e:
            print(f"Failed to save favorite to HDFS: {e}")
    
    def read_ratings(self):
        """读取所有评分数据"""
        if not self.client:
            return []
        ratings = []
        try:
            files = self.client.list(f'{self.base_path}/ratings')
            for file in files:
                if file.endswith('.json'):
                    with self.client.read(f'{self.base_path}/ratings/{file}') as reader:
                        data = json.loads(reader.read().decode('utf-8'))
                        ratings.append(data)
        except Exception as e:
            print(f"Error reading ratings from HDFS: {e}")
        return ratings
    
    def save_recommendations(self, recommendations, recommend_type='personalized'):
        """保存推荐结果到HDFS"""
        if not self.client:
            return
        try:
            data = {
                'type': recommend_type,
                'timestamp': datetime.now().isoformat(),
                'recommendations': recommendations,
            }
            file_path = f'{self.base_path}/recommendations/{recommend_type}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
            self.client.write(file_path, json.dumps(data), overwrite=False)
        except Exception as e:
            print(f"Failed to save recommendations to HDFS: {e}")
