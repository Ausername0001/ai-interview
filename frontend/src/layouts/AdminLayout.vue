
<template>
  <el-container class="layout">
    <el-aside width="220px" class="sidebar">
      <div class="logo">
        AI 面试官
      </div>

      <el-menu
        router
        :default-active="$route.path"
        class="menu"
      >
        <el-menu-item index="/admin/dashboard">
          <el-icon><House /></el-icon>
          <span>工作台</span>
        </el-menu-item>

        <el-menu-item index="/admin/resumes">
          <el-icon><Document /></el-icon>
          <span>简历管理</span>
        </el-menu-item>

        <el-menu-item index="/admin/interviews">
          <el-icon><ChatDotRound /></el-icon>
          <span>面试记录</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="header">
        智能招聘与面试管理平台
      </el-header>

      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import {
  House,
  Document,
  ChatDotRound
} from '@element-plus/icons-vue'
</script>

<style scoped>
.layout {
  min-height: 100vh;
  background: #f5f7fa;
}

.sidebar {
  background: #ffffff;
  border-right: 1px solid #ebeef5;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  font-weight: bold;
  color: #303133;
  border-bottom: 1px solid #ebeef5;
}

.menu {
  border-right: none;
  padding-top: 15px;
}

.header {
  height: 60px;
  display: flex;
  align-items: center;
  background: #ffffff;
  border-bottom: 1px solid #ebeef5;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.main {
  padding: 24px;
}
</style>
