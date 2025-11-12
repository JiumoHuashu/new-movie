<template>
  <div class="home">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>欢迎使用电影推荐系统</span>
        </div>
      </template>
      <div class="welcome-content">
        <h2>基于Django + Hadoop + PySpark的电影推荐系统</h2>
        <p>本系统使用协同过滤算法为您推荐个性化电影</p>
        <el-row :gutter="20" style="margin-top: 30px;">
          <el-col :span="8">
            <el-card shadow="hover">
              <h3>热门推荐</h3>
              <p>基于所有用户观影热度的通用推荐</p>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card shadow="hover">
              <h3>个性化推荐</h3>
              <p>基于您的历史行为的精准推荐</p>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card shadow="hover">
              <h3>电影浏览</h3>
              <p>浏览所有电影，进行评分和收藏</p>
            </el-card>
          </el-col>
        </el-row>
        <div style="margin-top: 30px;">
          <el-button type="primary" size="large" @click="$router.push('/movies')">
            开始浏览电影
          </el-button>
          <el-button type="success" size="large" @click="$router.push('/recommendations')">
            查看推荐
          </el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
export default {
  name: 'Home'
}
</script>

<style scoped>
.home {
  max-width: 1200px;
  margin: 0 auto;
}

.welcome-content {
  text-align: center;
  padding: 20px;
}

.welcome-content h2 {
  margin-bottom: 10px;
}

.welcome-content p {
  color: #666;
  font-size: 16px;
}
</style>



