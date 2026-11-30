<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h2>面试详情</h2>
        <p>查看本次面试的完整对话记录</p>
      </div>

      <div class="header-actions">
        <el-button @click="goBack">
          返回面试记录
        </el-button>

        <el-button
          v-if="interview?.summary"
          type="primary"
          @click="viewReport"
        >
          查看面试报告
        </el-button>
      </div>
    </div>

    <el-card v-loading="loading" shadow="never">
      <template v-if="interview">
        <div class="overview">
          <div class="overview-item">
            <span class="overview-label">面试编号</span>
            <span class="overview-value">{{ interview.session_id }}</span>
          </div>

          <div class="overview-item">
            <span class="overview-label">面试时间</span>
            <span class="overview-value">
              {{ formatDate(interview.started_at) }}
            </span>
          </div>

          <div class="overview-item">
            <span class="overview-label">当前阶段</span>
            <span class="overview-value">
              {{ interview.stage_name || interview.stage }}
            </span>
          </div>

          <div class="overview-item">
            <span class="overview-label">对话轮数</span>
            <span class="overview-value">
              {{ interview.total_turns }}
            </span>
          </div>

          <div class="overview-item">
            <span class="overview-label">面试状态</span>
            <el-tag :type="interview.completed ? 'success' : 'warning'">
              {{ interview.completed ? '已完成' : '进行中' }}
            </el-tag>
          </div>
        </div>

        <el-divider />

        <div class="section-title">
          <h3>面试对话</h3>
          <span>{{ interview.history?.length || 0 }} 条消息</span>
        </div>

        <div v-if="interview.history?.length" class="conversation">
          <div
            v-for="(item, index) in interview.history"
            :key="index"
            class="message-row"
            :class="item.role === 'assistant' ? 'assistant' : 'candidate'"
          >
            <div class="message-content">
              <div class="message-role">
                {{ item.role === 'assistant' ? 'AI 面试官' : '候选人' }}
              </div>

              <div class="message-bubble">
                {{ item.content }}
              </div>
            </div>
          </div>
        </div>

        <el-empty
          v-else
          description="暂无对话记录"
        />

        <el-divider />

        <div class="section-title">
          <h3>简历内容</h3>
        </div>

        <div class="resume-content">
          {{ interview.resume_text || '暂无简历内容' }}
        </div>
      </template>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const interview = ref(null)

async function loadInterview() {
  loading.value = true

  try {
    const sessionId = route.params.sessionId

    const response = await axios.get(
      `/api/session/${sessionId}`
    )

    interview.value = response.data
  } catch (error) {
    console.error('获取面试详情失败：', error)

    ElMessage.error(
      error.response?.data?.detail || '获取面试详情失败'
    )
  } finally {
    loading.value = false
  }
}

function goBack() {
  router.push('/admin/interviews')
}

function viewReport() {
  router.push(`/admin/reports/${route.params.sessionId}`)
}

function formatDate(value) {
  if (!value) return '-'

  return new Date(value).toLocaleString('zh-CN', {
    hour12: false
  })
}

onMounted(() => {
  loadInterview()
})
</script>

<style scoped>
.page {
  width: 100%;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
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

.header-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.overview {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 20px;
}

.overview-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 0;
}

.overview-label {
  color: #909399;
  font-size: 13px;
}

.overview-value {
  color: #303133;
  font-size: 14px;
  overflow-wrap: anywhere;
}

.section-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 20px 0;
}

.section-title h3 {
  margin: 0;
  color: #303133;
  font-size: 17px;
}

.section-title span {
  color: #909399;
  font-size: 13px;
}

.conversation {
  display: flex;
  flex-direction: column;
  gap: 22px;
  padding: 8px 0;
}

.message-row {
  display: flex;
  width: 100%;
}

.message-row.assistant {
  justify-content: flex-start;
}

.message-row.candidate {
  justify-content: flex-end;
}

.message-content {
  max-width: 78%;
  min-width: 120px;
}

.message-row.candidate .message-content {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.message-role {
  margin-bottom: 7px;
  color: #909399;
  font-size: 12px;
}

.message-bubble {
  padding: 13px 16px;
  border-radius: 10px;
  background: #f2f3f5;
  color: #303133;
  font-size: 14px;
  line-height: 1.8;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.message-row.candidate .message-bubble {
  background: #ecf5ff;
  text-align: left;
}

.resume-content {
  max-height: 400px;
  overflow-y: auto;
  padding: 16px;
  border-radius: 6px;
  background: #f7f8fa;
  color: #606266;
  font-size: 14px;
  line-height: 1.8;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

@media (max-width: 768px) {
  .page-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .message-content {
    max-width: 92%;
  }
}
</style>
