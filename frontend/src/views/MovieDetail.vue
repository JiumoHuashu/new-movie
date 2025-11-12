<template>
  <div class="movie-detail" v-loading="loading">
    <el-card v-if="movie">
      <el-row :gutter="20">
        <el-col :span="6">
          <div class="poster">
            <img
              v-if="movie.poster_url"
              :src="movie.poster_url"
              :alt="movie.title"
            />
            <div v-else class="no-poster">{{ movie.title }}</div>
          </div>
        </el-col>
        <el-col :span="18">
          <h1>{{ movie.title }}</h1>
          <div class="movie-meta">
            <el-rate
              v-model="movie.average_rating"
              disabled
              show-score
              text-color="#ff9900"
              score-template="{value}"
            />
            <span class="rating-count">({{ movie.rating_count }} 人评分)</span>
          </div>
          <div class="genres" style="margin: 20px 0;">
            <el-tag
              v-for="genre in movie.genres"
              :key="genre.id"
              size="large"
              style="margin-right: 10px;"
            >
              {{ genre.name }}
            </el-tag>
          </div>
          <div class="info">
            <p><strong>发布日期:</strong> {{ movie.release_date || '未知' }}</p>
            <p v-if="movie.imdb_url">
              <strong>IMDB:</strong>
              <a :href="movie.imdb_url" target="_blank">{{ movie.imdb_url }}</a>
            </p>
          </div>
          <div class="description" v-if="movie.description">
            <h3>简介</h3>
            <p>{{ movie.description }}</p>
          </div>
          
          <div class="actions" style="margin-top: 30px;">
            <el-rate
              v-model="userRating"
              :max="5"
              allow-half
              show-text
              @change="handleRate"
              v-if="isAuthenticated"
            />
            <el-button
              :type="movie.is_favorite ? 'danger' : 'primary'"
              @click="toggleFavorite"
              v-if="isAuthenticated"
            >
              {{ movie.is_favorite ? '取消收藏' : '收藏' }}
            </el-button>
          </div>
        </el-col>
      </el-row>
    </el-card>

    <el-card style="margin-top: 20px;" v-if="similarMovies.length > 0">
      <template #header>
        <span>相似推荐</span>
      </template>
      <el-row :gutter="20">
        <el-col :span="6" v-for="similar in similarMovies" :key="similar.id" style="margin-bottom: 20px;">
          <el-card shadow="hover" @click="goToDetail(similar.id)" style="cursor: pointer;">
            <div class="movie-poster">
              <img
                v-if="similar.poster_url"
                :src="similar.poster_url"
                :alt="similar.title"
                style="width: 100%; height: 200px; object-fit: cover;"
              />
              <div v-else class="no-poster">{{ similar.title }}</div>
            </div>
            <h4>{{ similar.title }}</h4>
          </el-card>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'MovieDetail',
  data() {
    return {
      movie: null,
      similarMovies: [],
      loading: false,
      userRating: 0,
      isAuthenticated: false
    }
  },
  mounted() {
    this.checkAuth()
    this.loadMovie()
  },
  methods: {
    async checkAuth() {
      try {
        await axios.get('/auth/profile/')
        this.isAuthenticated = true
      } catch (error) {
        this.isAuthenticated = false
      }
    },
    async loadMovie() {
      this.loading = true
      try {
        const id = this.$route.params.id
        const response = await axios.get(`/movies/${id}/`)
        this.movie = response.data
        this.userRating = this.movie.user_rating || 0
        
        // 加载相似电影
        const similarResponse = await axios.get(`/movies/${id}/similar/`)
        this.similarMovies = similarResponse.data.slice(0, 4)
      } catch (error) {
        this.$message.error('加载电影详情失败')
        this.$router.push('/movies')
      } finally {
        this.loading = false
      }
    },
    async handleRate(value) {
      if (!this.isAuthenticated) {
        this.$message.warning('请先登录')
        this.$router.push('/login')
        return
      }
      
      try {
        const ratingData = {
          movie: this.movie.id,
          rating: value
        }
        
        // 检查是否已有评分
        const existingRating = this.movie.user_rating
        if (existingRating) {
          await axios.put(`/ratings/${existingRating}/`, ratingData)
        } else {
          await axios.post('/ratings/', ratingData)
        }
        
        this.$message.success('评分成功')
        this.loadMovie() // 重新加载
      } catch (error) {
        this.$message.error('评分失败')
      }
    },
    async toggleFavorite() {
      if (!this.isAuthenticated) {
        this.$message.warning('请先登录')
        this.$router.push('/login')
        return
      }
      
      try {
        if (this.movie.is_favorite) {
          // 取消收藏
          const favorites = await axios.get('/favorites/')
          const favorite = favorites.data.find(f => f.movie === this.movie.id)
          if (favorite) {
            await axios.delete(`/favorites/${favorite.id}/`)
            this.$message.success('已取消收藏')
          }
        } else {
          // 添加收藏
          await axios.post('/favorites/', { movie: this.movie.id })
          this.$message.success('收藏成功')
        }
        this.loadMovie() // 重新加载
      } catch (error) {
        this.$message.error('操作失败')
      }
    },
    goToDetail(id) {
      this.$router.push(`/movies/${id}`)
    }
  }
}
</script>

<style scoped>
.movie-detail {
  max-width: 1200px;
  margin: 0 auto;
}

.poster {
  width: 100%;
  height: 400px;
  background-color: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
}

.poster img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-poster {
  padding: 20px;
  text-align: center;
  color: #999;
}

.movie-meta {
  display: flex;
  align-items: center;
  margin: 20px 0;
}

.rating-count {
  margin-left: 10px;
  color: #666;
}

.info {
  margin: 20px 0;
}

.info p {
  margin: 10px 0;
}

.description {
  margin-top: 20px;
}

.actions {
  display: flex;
  align-items: center;
  gap: 20px;
}

.movie-poster {
  height: 200px;
  background-color: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>



