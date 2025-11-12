# 快速启动指南

## 一键启动

```bash
# 1. 确保 Docker Desktop 正在运行
# 2. 进入项目目录
cd "D:\Users\tianxiaxiaoyao\Desktop\keshe\new movie"

# 3. 启动所有服务
docker-compose up -d

# 4. 查看服务状态
docker-compose ps

# 5. 查看日志（可选）
docker-compose logs -f django
```

## 首次启动说明

首次启动时，系统会：
1. 下载并构建所有 Docker 镜像（可能需要10-20分钟）
2. 启动 MySQL、Redis、Hadoop、Spark 等服务
3. 自动下载 MovieLens 100K 数据集（约5MB）
4. 初始化数据库并导入数据（可能需要5-10分钟）

**请耐心等待，整个过程可能需要15-30分钟。**

## 验证系统运行

### 1. 检查容器状态
```bash
docker-compose ps
```
所有容器应该显示为 "Up" 状态。

### 2. 访问前端
打开浏览器访问: http://localhost:8080

### 3. 访问后端API
打开浏览器访问: http://localhost:8000/api/statistics/

### 4. 访问Hadoop HDFS
打开浏览器访问: http://localhost:9870

## 测试账号

系统初始化后，可以使用以下账号登录：
- 用户名: `user_1` 到 `user_943`（任意一个）
- 密码: `password123`

或者注册新账号。

## 常见问题

### 问题1: 端口被占用
如果 8080、8000、3306 等端口被占用，修改 `docker-compose.yml` 中的端口映射。

### 问题2: 内存不足
确保 Docker Desktop 分配了至少 8GB 内存。

### 问题3: 数据下载失败
检查网络连接，或手动下载数据集到 `data/ml-100k/` 目录。

### 问题4: Django 容器启动失败
查看日志：
```bash
docker-compose logs django
```

通常是因为 MySQL 还未就绪，等待片刻后重启：
```bash
docker-compose restart django
```

## 停止服务

```bash
docker-compose down
```

## 完全清理（删除所有数据）

```bash
docker-compose down -v
```

注意：这会删除所有数据库数据和 HDFS 数据。



