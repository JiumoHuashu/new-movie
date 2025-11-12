# 电影推荐系统

基于 Django + Hadoop + PySpark 的完整电影推荐系统，支持协同过滤推荐算法。

## 技术栈

- **前端**: Vue 3 + Element Plus + Axios
- **后端**: Django 4.2 + Django REST Framework
- **推荐算法**: PySpark 3.5 (协同过滤)
- **数据存储**: 
  - Hadoop HDFS (电影数据、用户行为数据)
  - MySQL 8.0 (用户信息、推荐结果)
  - Redis (推荐结果缓存)
- **部署**: Docker Compose

## 功能特性

1. **用户管理**
   - 用户注册/登录/退出
   - 个人中心（观影历史、收藏、评分记录）

2. **电影浏览**
   - 电影列表展示（支持搜索、类型筛选、评分筛选）
   - 电影详情页（评分、收藏、相似推荐）

3. **推荐系统**
   - 热门推荐（基于所有用户观影热度）
   - 个性化推荐（基于用户历史行为的协同过滤）
   - 支持手动触发推荐算法重新计算

4. **数据管理**
   - 自动下载 MovieLens 100K 数据集
   - 数据清洗和特征提取
   - 数据同步至 HDFS 和 MySQL

## 前置要求

- Docker Desktop 版本 ≥ 4.20
- 系统内存 ≥ 8GB
- 磁盘空间 ≥ 5GB

## 快速开始

### 一键部署

```bash
# 克隆或下载项目后，进入项目目录
cd movie-recommend-system

# 启动所有服务（首次启动会自动下载数据集，可能需要较长时间）
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f django
```

### 访问系统

- **前端页面**: http://localhost:8080
- **后端API**: http://localhost:8000/api
- **Hadoop HDFS Web UI**: http://localhost:9870
- **MySQL**: localhost:3306
  - 用户名: `movie_user`
  - 密码: `movie_pass`
  - 数据库: `movie_recommend`

### 测试账号

系统初始化时会自动创建测试用户，您也可以注册新账号：

- 用户名: `user_1` 到 `user_943` (MovieLens数据集中的用户)
- 默认密码: `password123`

或者注册新用户：
- 访问 http://localhost:8080/register
- 填写用户名、邮箱、密码完成注册

## 项目结构

```
movie-recommend-system/
├── frontend/              # Vue 前端代码
│   ├── src/
│   │   ├── views/        # 页面组件
│   │   ├── router/       # 路由配置
│   │   └── App.vue       # 根组件
│   └── package.json
├── backend/               # Django 后端代码
│   ├── api/              # REST API
│   ├── models/           # 数据模型
│   ├── recommend/        # 推荐算法模块
│   │   ├── collaborative_filtering.py  # 协同过滤算法
│   │   ├── recommend_script.py         # Spark推荐脚本
│   │   └── tasks.py                     # Celery任务
│   ├── utils/            # 工具类
│   │   ├── hdfs_client.py    # HDFS客户端
│   │   └── spark_client.py   # Spark客户端
│   ├── movie_recommend/  # Django项目配置
│   └── requirements.txt
├── docker/               # Docker配置文件
│   ├── Dockerfile.django
│   ├── Dockerfile.vue
│   └── nginx.conf
├── data/                 # 数据目录（数据集下载到此）
├── docker-compose.yml    # Docker Compose配置
└── README.md
```

## 使用说明

### 1. 浏览电影

- 访问 http://localhost:8080/movies
- 支持按电影名称搜索
- 支持按类型和评分筛选
- 点击电影卡片查看详情

### 2. 评分和收藏

- 登录后，在电影详情页可以：
  - 对电影进行1-5星评分
  - 收藏/取消收藏电影
- 所有操作会实时同步到 HDFS 和 MySQL

### 3. 查看推荐

- 访问 http://localhost:8080/recommendations
- 切换"个性化推荐"和"热门推荐"
- 点击"重新计算推荐"按钮手动触发推荐算法

### 4. 个人中心

- 访问 http://localhost:8080/profile
- 查看个人评分记录
- 查看收藏的电影列表

## 推荐算法说明

系统实现了两种推荐模式：

1. **热门推荐**: 基于所有用户评分数量和平均分的综合排序
2. **个性化推荐**: 基于协同过滤算法
   - 用户-物品协同过滤（ALS模型）
   - 基于物品的协同过滤（相似电影推荐）

推荐结果会缓存到 Redis（有效期1小时），提升查询速度。

## 数据流程

1. **数据初始化**
   - 自动下载 MovieLens 100K 数据集
   - 数据清洗和格式转换
   - 导入到 MySQL 和 HDFS

2. **用户行为记录**
   - 用户评分 → 同步到 HDFS 和 MySQL
   - 用户收藏 → 同步到 HDFS 和 MySQL

3. **推荐计算**
   - PySpark 从 HDFS 读取数据
   - 执行协同过滤算法
   - 结果保存到 MySQL 和 Redis

## 常见问题

### 1. 容器启动失败

**问题**: Django 容器无法连接 MySQL

**解决**: 
```bash
# 检查 MySQL 容器是否正常运行
docker-compose ps mysql

# 查看 MySQL 日志
docker-compose logs mysql

# 重启服务
docker-compose restart django
```

### 2. 端口被占用

**问题**: 端口 8080、8000、3306 等已被占用

**解决**: 修改 `docker-compose.yml` 中的端口映射，例如：
```yaml
ports:
  - "8081:80"  # 前端改为8081
  - "8001:8000"  # 后端改为8001
```

### 3. 数据下载失败

**问题**: MovieLens 数据集下载超时

**解决**: 
- 检查网络连接
- 手动下载数据集到 `data/ml-100k/` 目录
- 数据集下载地址: http://files.grouplens.org/datasets/movielens/ml-100k.zip

### 4. HDFS 无法访问

**问题**: 无法访问 http://localhost:9870

**解决**:
```bash
# 检查 Hadoop 容器状态
docker-compose ps hadoop-namenode

# 查看 Hadoop 日志
docker-compose logs hadoop-namenode

# 重启 Hadoop 服务
docker-compose restart hadoop-namenode hadoop-datanode
```

### 5. 推荐结果为空

**问题**: 推荐页面显示"暂无推荐结果"

**解决**:
1. 确保已登录
2. 点击"重新计算推荐"按钮
3. 等待计算完成（可能需要几分钟）
4. 刷新页面查看结果

### 6. 内存不足

**问题**: 容器因内存不足被杀死

**解决**:
- 增加 Docker Desktop 的内存分配（建议 ≥ 8GB）
- 减少 Spark 的内存配置（修改 `recommend/recommend_script.py` 中的内存参数）

## 开发说明

### 本地开发（不使用 Docker）

#### 后端开发

```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

#### 前端开发

```bash
cd frontend
npm install
npm run serve
```

### 手动运行推荐算法

```bash
# 进入 Spark 容器
docker-compose exec spark bash

# 运行推荐脚本
cd /app/backend
python recommend/recommend_script.py
```

### 数据库管理

```bash
# 进入 MySQL 容器
docker-compose exec mysql mysql -u movie_user -pmovie_pass movie_recommend

# 或使用 Django 管理后台
# 访问 http://localhost:8000/admin
# 需要先创建超级用户: python manage.py createsuperuser
```

## 定时任务

系统使用 Celery 实现定时任务（每天凌晨2点重新计算推荐），需要在生产环境中启动 Celery worker：

```bash
# 在 Django 容器中
celery -A movie_recommend worker --loglevel=info
celery -A movie_recommend beat --loglevel=info
```

## 性能优化建议

1. **推荐结果缓存**: 已实现 Redis 缓存，减少数据库查询
2. **数据库索引**: 已在推荐结果表添加索引
3. **分页加载**: 电影列表和推荐结果支持分页
4. **异步任务**: 推荐计算使用 Celery 异步执行

## 许可证

本项目仅用于学习和研究目的。

## 技术支持

如遇到问题，请检查：
1. Docker 容器日志: `docker-compose logs [service_name]`
2. 系统资源使用情况
3. 网络连接状态

---

**注意**: 首次启动时，系统会自动下载 MovieLens 数据集（约5MB），并初始化数据，整个过程可能需要5-10分钟，请耐心等待。



