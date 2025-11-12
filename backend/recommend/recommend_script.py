#!/usr/bin/env python
"""
推荐算法主脚本（可在Spark中独立运行）
"""
import sys
import os
from pyspark.sql import SparkSession
from pyspark.ml.recommendation import ALS
from pyspark.sql.functions import col, count, avg, desc
import json

# 添加项目路径
sys.path.insert(0, '/app/backend')

def main():
    """主函数"""
    # 初始化Spark
    spark = SparkSession.builder \
        .appName("MovieRecommendation") \
        .master("local[*]") \
        .config("spark.driver.memory", "2g") \
        .config("spark.executor.memory", "2g") \
        .config("spark.sql.warehouse.dir", "/tmp/spark-warehouse") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")
    
    try:
        # HDFS路径
        hdfs_url = os.environ.get('HDFS_BASE_URL', 'hdfs://hadoop-namenode:9000')
        ratings_path = f"{hdfs_url}/user/movie/data/cleaned/ratings.csv"
        
        print(f"Loading ratings from {ratings_path}")
        
        # 加载数据
        ratings_df = spark.read.csv(
            ratings_path,
            header=True,
            inferSchema=True,
            sep=','
        )
        
        print(f"Loaded {ratings_df.count()} ratings")
        
        # 准备数据
        ratings = ratings_df.select(
            col("user_id").cast("int").alias("userId"),
            col("movie_id").cast("int").alias("movieId"),
            col("rating").cast("float").alias("rating")
        ).filter(col("rating").isNotNull())
        
        # 1. 热门推荐
        print("Calculating popular recommendations...")
        popular = ratings.groupBy("movieId") \
            .agg(
                count("rating").alias("rating_count"),
                avg("rating").alias("avg_rating")
            ) \
            .filter(col("rating_count") >= 10) \
            .orderBy(desc("rating_count"), desc("avg_rating")) \
            .limit(50)
        
        popular_list = []
        for row in popular.collect():
            popular_list.append({
                'movie_id': int(row.movieId),
                'score': float(row.avg_rating * row.rating_count)
            })
        
        # 2. 个性化推荐（ALS模型）
        print("Training ALS model...")
        (training, test) = ratings.randomSplit([0.8, 0.2])
        
        als = ALS(
            maxIter=10,
            regParam=0.1,
            userCol="userId",
            itemCol="movieId",
            ratingCol="rating",
            coldStartStrategy="drop",
            rank=10
        )
        
        model = als.fit(training)
        
        # 为所有用户生成推荐
        print("Generating personalized recommendations...")
        all_users = ratings.select("userId").distinct()
        personalized_recommendations = model.recommendForUserSubset(all_users, 20)
        
        personalized_list = []
        for row in personalized_recommendations.collect():
            user_id = int(row.userId)
            for rec in row.recommendations:
                personalized_list.append({
                    'user_id': user_id,
                    'movie_id': int(rec.movieId),
                    'score': float(rec.rating)
                })
        
        # 保存结果
        output_path = f"{hdfs_url}/user/movie/data/recommendations"
        
        # 保存热门推荐
        popular_json = json.dumps({
            'type': 'popular',
            'recommendations': popular_list
        })
        spark.sparkContext.parallelize([popular_json]).saveAsTextFile(
            f"{output_path}/popular.json"
        )
        
        # 保存个性化推荐
        personalized_json = json.dumps({
            'type': 'personalized',
            'recommendations': personalized_list
        })
        spark.sparkContext.parallelize([personalized_json]).saveAsTextFile(
            f"{output_path}/personalized.json"
        )
        
        print(f"Generated {len(popular_list)} popular recommendations")
        print(f"Generated {len(personalized_list)} personalized recommendations")
        print("Recommendations saved to HDFS")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        spark.stop()

if __name__ == '__main__':
    main()



