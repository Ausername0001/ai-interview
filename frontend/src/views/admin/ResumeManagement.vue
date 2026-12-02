
<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h2>简历管理</h2>
        <p>管理候选人上传的简历档案，同一份简历只保留一条记录</p>
      </div>

      <el-button type="primary" :loading="loading" @click="loadResumes">
        刷新列表
      </el-button>
    </div>

    <el-card shadow="never">
      <div class="list-info">
        共 {{ resumes.length }} 份简历
      </div>

      <el-table
        v-loading="loading"
        :data="resumes"
        stripe
        style="width: 100%"
        empty-text="暂无候选人简历"
      >
        <el-table-column
          prop="filename"
          label="简历文件名"
          min-width="220"
          show-overflow-tooltip
        />

        <el-table-column
          prop="uploaded_at"
          label="上传时间"
          min-width="190"
        >
          <template #default="{ row }">
            {{ formatDate(row.uploaded_at) }}
          </template>
        </el-table-column>

        <el-table-column
          prop="interview_count"
          label="关联面试次数"
          width="130"
        >
          <template #default="{ row }">
            <el-tag type="info">
              {{ row.interview_count }} 次
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              link
              @click="viewResume(row)"
            >
              查看简历
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      title="简历详情"
      width="700px"
      destroy-on-close
    >
      <div v-if="selectedResume" class="resume-detail">
        <div class="resume-meta">
          <div>
            <span class="meta-label">文件名：</span>
            {{ selectedResume.filename }}
          </div>
          <div>
            <span class="meta-label">上传时间：</span>
            {{ formatDate(selectedResume.uploaded_at) }}
          </div>
        </div>

        <el-divider />

        <div class="resume-content">
          {{ selectedResume.resume_text }}
        </div>
      </div>

      <template #footer>
        <el-button @click="dialogVisible = false">
          关闭
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const resumes = ref([])
const loading = ref(false)

const dialogVisible = ref(false)
const selectedResume = ref(null)

async function loadResumes() {
  loading.value = true

  try {
    const response = await axios.get('/api/resumes')
    resumes.value = response.data.resumes || []
  } catch (error) {
    console.error('获取简历列表失败：', error)
    ElMessage.error(
      error.response?.data?.detail || '获取简历列表失败'
    )
  } finally {
    loading.value = false
  }
}

async function viewResume(row) {
  try {
    const response = await axios.get(
      `/api/resume/${row.resume_id}`
    )

    selectedResume.value = response.data
    dialogVisible.value = true
  } catch (error) {
    console.error('获取简历详情失败：', error)
    ElMessage.error(
      error.response?.data?.detail || '获取简历详情失败'
    )
  }
}

function formatDate(value) {
  if (!value) return '-'

  return new Date(value).toLocaleString('zh-CN', {
    hour12: false
  })
}

onMounted(() => {
  loadResumes()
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

.resume-meta {
  display: flex;
  flex-direction: column;
  gap: 10px;
  color: #606266;
  font-size: 14px;
}

.meta-label {
  color: #909399;
}

.resume-content {
  max-height: 450px;
  overflow-y: auto;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  line-height: 1.8;
  color: #303133;
  font-size: 14px;
}
</style>
