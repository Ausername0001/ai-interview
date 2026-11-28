
<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h2>简历管理</h2>
        <p>查看候选人提交的简历及面试情况</p>
      </div>

      <el-button type="primary" @click="loadSessions">
        刷新列表
      </el-button>
    </div>

    <el-card shadow="never">
      <el-table
        v-loading="loading"
        :data="sessions"
        stripe
        style="width: 100%"
        empty-text="暂无候选人简历"
      >
        <el-table-column
          prop="candidate_name"
          label="候选人"
          min-width="140"
        />

        <el-table-column
          prop="position"
          label="应聘岗位"
          min-width="140"
        />

        <el-table-column
          prop="started_at"
          label="上传/面试时间"
          min-width="180"
        />

        <el-table-column
          label="面试状态"
          width="120"
        >
          <template #default="{ row }">
            <el-tag :type="row.completed ? 'success' : 'warning'">
              {{ row.completed ? '已完成' : '进行中' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column
          label="操作"
          width="120"
          fixed="right"
        >
          <template #default="{ row }">
            <el-button
              type="primary"
              link
              @click="viewInterview(row)"
            >
              查看面试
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
    console.error('获取简历列表失败：', error)
    ElMessage.error(
      error.response?.data?.detail || '获取简历列表失败'
    )
  } finally {
    loading.value = false
  }
}

function viewInterview(row) {
  router.push(`/admin/reports/${row.session_id}`)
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
</style>
