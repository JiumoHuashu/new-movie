# 故障排查指南

## Spark 镜像问题

如果遇到 Spark 镜像拉取失败，有以下解决方案：

### 方案1：使用预构建镜像（推荐）

如果 `apache/spark-py:3.4.1` 不可用，尝试以下版本：

```yaml
# 在 docker-compose.yml 中修改
spark:
  image: apache/spark-py:3.3.4  # 或其他可用版本
```

### 方案2：使用自定义构建（当前配置）

当前配置已使用自定义 Dockerfile 构建 Spark 镜像，这需要更长的构建时间，但更可靠。

如果构建失败，可以：

1. **手动构建 Spark 镜像**：
```bash
docker build -f docker/Dockerfile.spark -t movie-spark:latest .
```

2. **修改 docker-compose.yml 使用本地镜像**：
```yaml
spark:
  image: movie-spark:latest
  # ... 其他配置
```

### 方案3：使用 Jupyter PySpark 镜像（备选）

如果以上方案都不行，可以使用：

```yaml
spark:
  image: jupyter/pyspark-notebook:latest
  # ... 其他配置
```

## 其他常见问题

### 1. MySQL 连接失败

**症状**：Django 容器无法连接 MySQL

**解决**：
```bash
# 检查 MySQL 是否就绪
docker-compose ps mysql
docker-compose logs mysql

# 增加等待时间（修改 docker-compose.yml）
command: >
  sh -c "sleep 30 &&  # 增加等待时间
         python manage.py migrate &&
         ..."
```

### 2. Hadoop HDFS 无法访问

**症状**：无法访问 http://localhost:9870

**解决**：
```bash
# 检查 Hadoop 容器
docker-compose ps hadoop-namenode
docker-compose logs hadoop-namenode

# 重启 Hadoop
docker-compose restart hadoop-namenode hadoop-datanode
```

### 3. 端口冲突

**症状**：端口已被占用

**解决**：修改 `docker-compose.yml` 中的端口映射：
```yaml
ports:
  - "8081:80"    # 前端改为 8081
  - "8001:8000"  # 后端改为 8001
```

### 4. 内存不足

**症状**：容器被杀死或运行缓慢

**解决**：
1. 增加 Docker Desktop 内存分配（建议 ≥ 8GB）
2. 减少 Spark 内存配置：
```python
# 在 recommend_script.py 中
.config("spark.driver.memory", "1g")  # 从 2g 改为 1g
.config("spark.executor.memory", "1g")
```

### 5. 数据下载失败

**症状**：MovieLens 数据集下载超时

**解决**：
1. 检查网络连接
2. 手动下载数据集：
   - 下载地址：http://files.grouplens.org/datasets/movielens/ml-100k.zip
   - 解压到 `data/ml-100k/` 目录
3. 重新运行初始化：
```bash
docker-compose exec django python manage.py init_data --data-dir /data
```

### 6. 清理并重新开始

如果遇到无法解决的问题：

```bash
# 停止所有容器
docker-compose down

# 删除所有数据卷（注意：会删除所有数据）
docker-compose down -v

# 清理未使用的镜像
docker system prune -a

# 重新启动
docker-compose up -d --build
```

## 验证步骤

启动后，按以下顺序验证：

1. **检查所有容器状态**：
```bash
docker-compose ps
```
所有容器应显示 "Up" 状态。

2. **检查日志**：
```bash
docker-compose logs django
docker-compose logs spark
```

3. **测试连接**：
- 前端：http://localhost:8080
- 后端：http://localhost:8000/api/statistics/
- HDFS：http://localhost:9870

4. **检查数据库**：
```bash
docker-compose exec mysql mysql -u movie_user -pmovie_pass movie_recommend -e "SHOW TABLES;"
```

## 获取帮助

如果问题仍然存在，请提供：
1. `docker-compose ps` 的输出
2. 相关容器的日志：`docker-compose logs [container_name]`
3. 错误消息的完整内容

