<template>
  <div class="recommendations">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>电影推荐</span>
          <div>
            <el-radio-group v-model="recommendType" @change="loadRecommendations">
              <el-radio-button label="personalized">个性化推荐</el-radio-button>
              <el-radio-button label="popular">热门推荐</el-radio-button>
            </el-radio-group>
            <el-button
              type="primary"
              style="margin-left: 20px;"
              @click="triggerRecommendation"
              :loading="triggering"
            >
              重新计算推荐
            </el-button>
          </div>
        </div>
      </template>

      <div v-if="loading" style="text-align: center; padding: 50px;">
        <el-icon class="is-loading" style="font-size: 50px;"><Loading /></el-icon>
        <p>加载推荐结果中...</p>
      </div>

      <div v-else-if="movies.length === 0" style="text-align: center; padding: 50px;">
        <el-empty description="暂无推荐结果">
          <el-button type="primary" @click="triggerRecommendation">立即计算推荐</el-button>
        </el-empty>
      </div>

      <el-row :gutter="20" v-else>
        <el-col :span="6" v-for="movie in movies" :key="movie.id" style="margin-bottom: 20px;">
          <el-card shadow="hover" @click="goToDetail(movie.id)" style="cursor: pointer;">
            <div class="movie-poster">
              <img
                v-if="movie.poster_url"
                :src="movie.poster_url"
                :alt="movie.title"
                style="width: 100%; height: 300px; object-fit: cover;"
              />
              <div v-else class="no-poster">{{ movie.title }}</div>
            </div>
            <div class="movie-info">
              <h3>{{ movie.title }}</h3>
              <div class="movie-meta">
                <el-rate
                  v-model="movie.average_rating"
                  disabled
                  show-score
                  text-color="#ff9900"
                  score-template="{value}"
                />
                <span class="rating-count">({{ movie.rating_count }})</span>
              </div>
              <div class="genres">
                <el-tag
                  v-for="genre in movie.genres"
                  :key="genre.id"
                  size="small"
                  style="margin-right: 5px;"
                >
                  {{ genre.name }}
                </el-tag>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import { Loading } from '@element-plus/icons-vue'

export default {
  name: 'Recommendations',
  components: {
    Loading
  },
  data() {
    return {
      movies: [],
      loading: false,
      recommendType: 'personalized',
      triggering: false
    }
  },
  mounted() {
    this.loadRecommendations()
  },
  methods: {
    async loadRecommendations() {
      this.loading = true
      try {
        const response = await axios.get('/recommendations/', {
          params: { type: this.recommendType }
        })
        this.movies = response.data.movies || []
      } catch (error) {
        if (error.response?.status === 401) {
          this.$message.warning('请先登录以查看个性化推荐')
          this.$router.push('/login')
        } else {
          this.$message.error('加载推荐失败')
        }
        this.movies = []
      } finally {
        this.loading = false
      }
    },
    async triggerRecommendation() {
      this.triggering = true
      try {
        await axios.post('/recommendations/trigger/')
        this.$message.success('推荐计算任务已启动，请稍后刷新查看结果')
        // 3秒后自动刷新
        setTimeout(() => {
          this.loadRecommendations()
        }, 3000)
      } catch (error) {
        this.$message.error('启动推荐计算失败')
      } finally {
        this.triggering = false
      }
    },
    goToDetail(id) {
      this.$router.push(`/movies/${id}`)
    }
  }
}
</script>

<style scoped>
.recommendations {
  max-width: 1400px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.movie-poster {
  height: 300px;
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

.movie-info {
  padding: 10px 0;
}

.movie-info h3 {
  margin: 10px 0;
  font-size: 16px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.movie-meta {
  display: flex;
  align-items: center;
  margin: 10px 0;
}

.rating-count {
  margin-left: 10px;
  color: #999;
  font-size: 12px;
}

.genres {
  margin-top: 10px;
}
</style>



