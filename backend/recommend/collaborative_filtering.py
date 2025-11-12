"""
协同过滤推荐算法（PySpark实现）
"""
from pyspark.sql import SparkSession
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.sql.functions import col, count, avg, desc
import os


class CollaborativeFiltering:
    """协同过滤推荐算法"""
    
    def __init__(self, hdfs_url='hdfs://hadoop-namenode:9000'):
        self.hdfs_url = hdfs_url
        self.spark = SparkSession.builder \
            .appName("MovieRecommendation") \
            .config("spark.master", "local[*]") \
            .config("spark.driver.memory", "2g") \
            .config("spark.executor.memory", "2g") \
            .getOrCreate()
        self.spark.sparkContext.setLogLevel("WARN")
    
    def load_data(self, ratings_path):
        """从HDFS加载评分数据"""
        full_path = f"{self.hdfs_url}{ratings_path}"
        df = self.spark.read.csv(
            full_path,
            header=True,
            inferSchema=True,
            sep='\t'
        )
        return df
    
    def train_als_model(self, ratings_df, rank=10, max_iter=10, reg_param=0.1):
        """训练ALS模型（用户-物品协同过滤）"""
        # 准备数据
        ratings = ratings_df.select(
            col("user_id").cast("int").alias("userId"),
            col("movie_id").cast("int").alias("movieId"),
            col("rating").cast("float").alias("rating")
        ).filter(col("rating").isNotNull())
        
        # 划分训练集和测试集
        (training, test) = ratings.randomSplit([0.8, 0.2])
        
        # 训练ALS模型
        als = ALS(
            maxIter=max_iter,
            regParam=reg_param,
            userCol="userId",
            itemCol="movieId",
            ratingCol="rating",
            coldStartStrategy="drop",
            rank=rank
        )
        
        model = als.fit(training)
        
        # 评估模型
        predictions = model.transform(test)
        evaluator = RegressionEvaluator(
            metricName="rmse",
            labelCol="rating",
            predictionCol="prediction"
        )
        rmse = evaluator.evaluate(predictions)
        print(f"Root-mean-square error = {rmse}")
        
        return model
    
    def get_user_recommendations(self, model, user_id, num_recommendations=20):
        """获取用户个性化推荐"""
        user_df = self.spark.createDataFrame([(user_id,)], ["userId"])
        recommendations = model.recommendForUserSubset(user_df, num_recommendations)
        
        # 提取推荐结果
        result = []
        if recommendations.count() > 0:
            recs = recommendations.collect()[0].recommendations
            for rec in recs:
                result.append({
                    'movie_id': rec.movieId,
                    'score': rec.rating
                })
        return result
    
    def get_popular_recommendations(self, ratings_df, num_recommendations=20):
        """获取热门推荐（基于评分数量和平均分）"""
        popular = ratings_df.groupBy("movie_id") \
            .agg(
                count("rating").alias("rating_count"),
                avg("rating").alias("avg_rating")
            ) \
            .filter(col("rating_count") >= 10) \
            .orderBy(desc("rating_count"), desc("avg_rating")) \
            .limit(num_recommendations)
        
        result = []
        for row in popular.collect():
            result.append({
                'movie_id': row.movie_id,
                'score': float(row.avg_rating * row.rating_count)  # 综合分数
            })
        return result
    
    def get_item_based_recommendations(self, ratings_df, movie_id, num_recommendations=10):
        """基于物品的协同过滤推荐"""
        # 找到评分过该电影的用户
        users_rated_movie = ratings_df.filter(col("movie_id") == movie_id) \
            .select("user_id").distinct()
        
        # 这些用户还评分了哪些其他电影
        other_ratings = ratings_df.join(users_rated_movie, "user_id") \
            .filter(col("movie_id") != movie_id) \
            .groupBy("movie_id") \
            .agg(
                count("rating").alias("common_users"),
                avg("rating").alias("avg_rating")
            ) \
            .filter(col("common_users") >= 3) \
            .orderBy(desc("common_users"), desc("avg_rating")) \
            .limit(num_recommendations)
        
        result = []
        for row in other_ratings.collect():
            result.append({
                'movie_id': row.movie_id,
                'score': float(row.common_users * row.avg_rating)
            })
        return result
    
    def close(self):
        """关闭Spark会话"""
        self.spark.stop()



