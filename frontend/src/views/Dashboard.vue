
<template>
  <div class="dashboard">
    <!-- 页面标题 -->
    <div class="page-header">
      <div>
        <h2>工作台</h2>
        <p>AI 智能面试官系统数据总览</p>
      </div>

      <el-button
        :loading="loading"
        @click="loadStatistics"
      >
        <el-icon><Refresh /></el-icon>
        刷新数据
      </el-button>
    </div>

    <!-- 核心数据统计 -->
    <el-row :gutter="24" class="statistics">
      <!-- 简历数量 -->
      <el-col :xs="24" :sm="12">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div>
              <p class="stat-title">简历数量</p>

              <h2>
                <span v-if="loading">--</span>
                <span v-else>{{ resumeCount }}</span>
              </h2>

              <span class="stat-description">
                系统已存储的简历总数
              </span>
            </div>

            <div class="stat-icon resume-icon">
              <el-icon :size="30">
                <Document />
              </el-icon>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 面试数量 -->
      <el-col :xs="24" :sm="12">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div>
              <p class="stat-title">面试数量</p>

              <h2>
                <span v-if="loading">--</span>
                <span v-else>{{ interviewCount }}</span>
              </h2>

              <span class="stat-description">
                系统累计创建的面试总数
              </span>
            </div>

            <div class="stat-icon interview-icon">
              <el-icon :size="30">
                <ChatDotRound />
              </el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 数据加载错误提示 -->
    <el-alert
      v-if="errorMessage"
      :title="errorMessage"
      type="error"
      show-icon
      :closable="false"
      class="error-alert"
    />

    <!-- 页面底部 -->
    <div class="footer-tip">
      AI 智能面试官 · 智能招聘与面试管理平台
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

import {
  Document,
  ChatDotRound,
  Refresh
} from '@element-plus/icons-vue'

// ==========================================
// 一、统计数据
// ==========================================

const resumeCount = ref(0)
const interviewCount = ref(0)

const loading = ref(false)
const errorMessage = ref('')

// ==========================================
// 二、获取简历和面试数量
// ==========================================


async function loadStatistics() {
  loading.value = true
  errorMessage.value = ''

  try {
    // 同时获取简历和面试数据
    const [resumeResponse, interviewResponse] =
      await Promise.all([
        axios.get('/api/resumes'),
        axios.get('/api/sessions')
      ])

    const resumeData = resumeResponse.data
    const interviewData = interviewResponse.data

    // 检查接口返回结构
    if (
      typeof resumeData.total !== 'number' ||
      typeof interviewData.total !== 'number'
    ) {
      throw new Error('接口返回的数据格式不正确')
    }

    // 更新统计数量
    resumeCount.value = resumeData.total
    interviewCount.value = interviewData.total

  } catch (error) {
    console.error('获取工作台统计数据失败：', error)

    errorMessage.value =
      error.response?.data?.detail ||
      error.message ||
      '获取统计数据失败，请检查后端服务'

    ElMessage.error('工作台数据加载失败')

  } finally {
    loading.value = false
  }
}


// ==========================================
// 三、页面初始化
// ==========================================

onMounted(() => {
  loadStatistics()
})
</script>

<style scoped>
.dashboard {
  width: 100%;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 28px;
}

.page-header h2 {
  margin: 0 0 8px;
  font-size: 24px;
  color: #303133;
}

.page-header p {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

/* 数据统计区域 */
.statistics {
  margin-bottom: 30px;
}

.stat-card {
  border: none;
  border-radius: 12px;
  min-height: 160px;
}

.stat-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 110px;
  padding: 8px 12px;
}

.stat-title {
  color: #909399;
  font-size: 15px;
  margin: 0 0 16px;
}

.stat-content h2 {
  margin: 0 0 12px;
  font-size: 34px;
  font-weight: 600;
  color: #303133;
}

.stat-description {
  color: #a8abb2;
  font-size: 13px;
}

.stat-icon {
  width: 64px;
  height: 64px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.resume-icon {
  background: #ecf5ff;
  color: #409eff;
}

.interview-icon {
  background: #f0f9eb;
  color: #67c23a;
}

.error-alert {
  margin-top: 20px;
}

.footer-tip {
  text-align: center;
  color: #c0c4cc;
  font-size: 12px;
  padding: 20px 0;
}

@media (max-width: 768px) {
  .statistics .el-col + .el-col {
    margin-top: 16px;
  }
}
</style>
