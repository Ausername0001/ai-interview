
<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h2>面试记录</h2>
        <p>查看每一次面试的状态、对话记录和面试报告</p>
      </div>

      <el-button type="primary" :loading="loading" @click="loadSessions">
        刷新列表
      </el-button>
    </div>

    <el-card shadow="never">
      <div class="list-info">
        共 {{ sessions.length }} 条面试记录
      </div>

      <el-table
        v-loading="loading"
        :data="sessions"
        stripe
        style="width: 100%"
        empty-text="暂无面试记录"
      >
        <el-table-column
          prop="candidate_name"
          label="候选人"
          min-width="130"
        />

        <el-table-column
          prop="position"
          label="应聘岗位"
          min-width="130"
        />

        <el-table-column
          prop="started_at"
          label="面试时间"
          min-width="190"
        >
          <template #default="{ row }">
            {{ formatDate(row.started_at) }}
          </template>
        </el-table-column>

        <el-table-column
          prop="total_turns"
          label="对话轮数"
          width="110"
        />

        <el-table-column label="面试状态" width="110">
          <template #default="{ row }">
            <el-tag :type="row.completed ? 'success' : 'warning'">
              {{ row.completed ? '已完成' : '进行中' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="报告状态" width="110">
          <template #default="{ row }">
            <el-tag :type="row.has_summary ? 'success' : 'info'">
              {{ row.has_summary ? '已生成' : '未生成' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="190" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              link
              @click="viewInterview(row)"
            >
              查看详情
            </el-button>

            <el-button
              type="success"
              link
              :disabled="!row.has_summary"
              @click="viewReport(row)"
            >
              查看报告
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const router = useRouter()

const sessions = ref([])
const loading = ref(false)

async function loadSessions() {
  loading.value = true

  try {
    const response = await axios.get('/api/sessions')
    sessions.value = response.data.sessions || []
  } catch (error) {
    console.error('获取面试记录失败：', error)
    ElMessage.error(
      error.response?.data?.detail || '获取面试记录失败'
    )
  } finally {
    loading.value = false
  }
}

function viewInterview(row) {
  router.push(`/admin/interviews/${row.session_id}`)
}

function viewReport(row) {
  router.push(`/admin/reports/${row.session_id}`)
}

function formatDate(value) {
  if (!value) return '-'

  return new Date(value).toLocaleString('zh-CN', {
    hour12: false
  })
}

onMounted(() => {
  loadSessions()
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

.list-info {
  margin-bottom: 16px;
  color: #606266;
  font-size: 14px;
}
</style>
