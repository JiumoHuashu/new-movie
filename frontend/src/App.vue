<template>
  <div id="app">
    <el-container>
      <el-header>
        <div class="header-content">
          <h1>电影推荐系统</h1>
          <div class="user-info" v-if="isAuthenticated">
            <el-dropdown @command="handleCommand">
              <span class="el-dropdown-link">
                {{ currentUser.username }}
                <el-icon><arrow-down /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                  <el-dropdown-item command="logout">退出</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
          <div v-else>
            <el-button type="primary" @click="$router.push('/login')">登录</el-button>
            <el-button @click="$router.push('/register')">注册</el-button>
          </div>
        </div>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script>
import { ArrowDown } from '@element-plus/icons-vue'
import axios from 'axios'

export default {
  name: 'App',
  components: {
    ArrowDown
  },
  data() {
    return {
      isAuthenticated: false,
      currentUser: null
    }
  },
  mounted() {
    this.checkAuth()
  },
  methods: {
    async checkAuth() {
      try {
        const response = await axios.get('/auth/profile/')
        this.isAuthenticated = true
        this.currentUser = response.data.user
      } catch (error) {
        this.isAuthenticated = false
        this.currentUser = null
      }
    },
    handleCommand(command) {
      if (command === 'logout') {
        this.logout()
      } else if (command === 'profile') {
        this.$router.push('/profile')
      }
    },
    async logout() {
      try {
        await axios.post('/auth/logout/')
        this.isAuthenticated = false
        this.currentUser = null
        this.$router.push('/login')
        this.$message.success('退出成功')
      } catch (error) {
        this.$message.error('退出失败')
      }
    }
  }
}
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
}

.el-header {
  background-color: #409EFF;
  color: #fff;
  line-height: 60px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-content h1 {
  margin: 0;
  font-size: 24px;
}

.el-dropdown-link {
  cursor: pointer;
  color: #fff;
  display: flex;
  align-items: center;
}

.el-main {
  min-height: calc(100vh - 60px);
  padding: 20px;
}
</style>



