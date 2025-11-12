<template>
  <div class="profile">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card>
          <template #header>
            <span>个人信息</span>
          </template>
          <div v-if="profile">
            <p><strong>用户名:</strong> {{ profile.user.username }}</p>
            <p><strong>邮箱:</strong> {{ profile.user.email || '未设置' }}</p>
            <p v-if="profile.age"><strong>年龄:</strong> {{ profile.age }}</p>
            <p v-if="profile.gender"><strong>性别:</strong> {{ profile.gender }}</p>
            <p v-if="profile.occupation"><strong>职业:</strong> {{ profile.occupation }}</p>
          </div>
        </el-card>
      </el-col>
      <el-col :span="18">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="我的评分" name="ratings">
            <el-table :data="ratings" v-loading="loadingRatings" style="width: 100%">
              <el-table-column prop="movie.title" label="电影" width="300"></el-table-column>
              <el-table-column prop="rating" label="评分" width="100">
                <template #default="scope">
                  <el-rate v-model="scope.row.rating" disabled></el-rate>
                </template>
              </el-table-column>
              <el-table-column prop="timestamp" label="评分时间"></el-table-column>
              <el-table-column label="操作">
                <template #default="scope">
                  <el-button
                    type="primary"
                    size="small"
                    @click="goToDetail(scope.row.movie.id)"
                  >
                    查看详情
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
          
          <el-tab-pane label="我的收藏" name="favorites">
            <el-row :gutter="20" v-loading="loadingFavorites">
              <el-col :span="6" v-for="favorite in favorites" :key="favorite.id" style="margin-bottom: 20px;">
                <el-card shadow="hover" @click="goToDetail(favorite.movie.id)" style="cursor: pointer;">
                  <div class="movie-poster">
                    <img
                      v-if="favorite.movie.poster_url"
                      :src="favorite.movie.poster_url"
                      :alt="favorite.movie.title"
                      style="width: 100%; height: 200px; object-fit: cover;"
                    />
                    <div v-else class="no-poster">{{ favorite.movie.title }}</div>
                  </div>
                  <h4>{{ favorite.movie.title }}</h4>
                </el-card>
              </el-col>
            </el-row>
            <el-empty v-if="!loadingFavorites && favorites.length === 0" description="暂无收藏"></el-empty>
          </el-tab-pane>
        </el-tabs>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'Profile',
  data() {
    return {
      profile: null,
      ratings: [],
      favorites: [],
      activeTab: 'ratings',
      loadingRatings: false,
      loadingFavorites: false
    }
  },
  mounted() {
    this.loadProfile()
    this.loadRatings()
    this.loadFavorites()
  },
  methods: {
    async loadProfile() {
      try {
        const response = await axios.get('/auth/profile/')
        this.profile = response.data
      } catch (error) {
        this.$message.error('加载用户信息失败')
      }
    },
    async loadRatings() {
      this.loadingRatings = true
      try {
        const response = await axios.get('/ratings/')
        this.ratings = response.data.results || response.data
      } catch (error) {
        this.$message.error('加载评分记录失败')
      } finally {
        this.loadingRatings = false
      }
    },
    async loadFavorites() {
      this.loadingFavorites = true
      try {
        const response = await axios.get('/favorites/')
        this.favorites = response.data.results || response.data
      } catch (error) {
        this.$message.error('加载收藏记录失败')
      } finally {
        this.loadingFavorites = false
      }
    },
    goToDetail(id) {
      this.$router.push(`/movies/${id}`)
    }
  }
}
</script>

<style scoped>
.profile {
  max-width: 1400px;
  margin: 0 auto;
}

.movie-poster {
  height: 200px;
  background-color: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
}

.no-poster {
  padding: 20px;
  text-align: center;
  color: #999;
}
</style>



