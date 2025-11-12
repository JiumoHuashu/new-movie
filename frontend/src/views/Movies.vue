<template>
  <div class="movies">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>电影列表</span>
          <div>
            <el-input
              v-model="searchQuery"
              placeholder="搜索电影..."
              style="width: 300px; margin-right: 10px;"
              @keyup.enter="loadMovies"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            <el-button @click="loadMovies">搜索</el-button>
          </div>
        </div>
      </template>
      
      <el-row :gutter="20" style="margin-bottom: 20px;">
        <el-col :span="6">
          <el-select v-model="selectedGenre" placeholder="选择类型" clearable @change="loadMovies">
            <el-option
              v-for="genre in genres"
              :key="genre.id"
              :label="genre.name"
              :value="genre.name"
            ></el-option>
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="minRating" placeholder="最低评分" clearable @change="loadMovies">
            <el-option label="3.0+" :value="3.0"></el-option>
            <el-option label="4.0+" :value="4.0"></el-option>
            <el-option label="4.5+" :value="4.5"></el-option>
          </el-select>
        </el-col>
      </el-row>

      <el-row :gutter="20" v-loading="loading">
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

      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadMovies"
        style="margin-top: 20px; text-align: center;"
      />
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import { Search } from '@element-plus/icons-vue'

export default {
  name: 'Movies',
  components: {
    Search
  },
  data() {
    return {
      movies: [],
      genres: [],
      loading: false,
      searchQuery: '',
      selectedGenre: '',
      minRating: null,
      currentPage: 1,
      pageSize: 20,
      total: 0
    }
  },
  mounted() {
    this.loadGenres()
    this.loadMovies()
  },
  methods: {
    async loadGenres() {
      try {
        const response = await axios.get('/genres/')
        this.genres = response.data.results || response.data
      } catch (error) {
        console.error('加载类型失败:', error)
      }
    },
    async loadMovies() {
      this.loading = true
      try {
        const params = {
          page: this.currentPage
        }
        if (this.searchQuery) {
          params.search = this.searchQuery
        }
        if (this.selectedGenre) {
          params.genre = this.selectedGenre
        }
        if (this.minRating) {
          params.min_rating = this.minRating
        }
        
        const response = await axios.get('/movies/', { params })
        if (response.data.results) {
          this.movies = response.data.results
          this.total = response.data.count
        } else {
          this.movies = response.data
          this.total = response.data.length
        }
      } catch (error) {
        this.$message.error('加载电影列表失败')
        console.error(error)
      } finally {
        this.loading = false
      }
    },
    goToDetail(id) {
      this.$router.push(`/movies/${id}`)
    }
  }
}
</script>

<style scoped>
.movies {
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



