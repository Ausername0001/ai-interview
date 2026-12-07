
<template>
  <div class="resume-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <div>
        <h2>简历上传</h2>
        <p>上传候选人简历，自动提取简历文本信息</p>
      </div>
    </div>

    <!-- 上传区域 -->
    <el-card shadow="never" class="upload-card">
      <template #header>
        <div class="card-title">
          <el-icon><Upload /></el-icon>
          <span>上传简历</span>
        </div>
      </template>

      <div
        class="upload-area"
        :class="{ 'is-dragging': isDragging }"
        @dragenter.prevent="handleDragEnter"
        @dragover.prevent="handleDragOver"
        @dragleave.prevent="handleDragLeave"
        @drop.prevent="handleDrop"
      >
        <el-icon class="upload-icon" :size="48">
          <DocumentAdd />
        </el-icon>

        <h3>
          {{ isDragging ? '释放鼠标，上传简历' : '选择候选人简历' }}
        </h3>

        <p>支持 PDF、DOCX 格式，文件大小不超过 10MB</p>

        <div class="upload-actions">
          <el-button
            type="primary"
            plain
            :disabled="loading || creatingSession"
            @click="selectFile"
          >
            <el-icon><FolderOpened /></el-icon>
            选择文件
          </el-button>
        </div>

        <div class="drag-tip">
          <el-icon><Upload /></el-icon>
          或者将简历文件拖拽到此区域
        </div>

        <input
          ref="fileInput"
          type="file"
          accept=".pdf,.docx"
          hidden
          @change="handleFileChange"
        />

        <!-- 已选择文件 -->
        <div v-if="selectedFile" class="selected-file">
          <el-icon class="file-icon"><Document /></el-icon>

          <span class="file-name">
            {{ selectedFile.name }}
          </span>

          <el-button
            text
            type="danger"
            :disabled="loading || creatingSession"
            @click="clearFile"
          >
            移除
          </el-button>
        </div>

        <!-- 上传解析按钮 -->
        <el-button
          type="primary"
          :disabled="!selectedFile || loading || creatingSession"
          :loading="loading"
          class="upload-button"
          @click="uploadResume"
        >
          {{ loading ? '正在解析...' : '上传并解析' }}
        </el-button>
      </div>
    </el-card>

    <!-- 解析结果 -->
    <el-card
      v-if="resumeResult"
      shadow="never"
      class="result-card"
    >
      <template #header>
        <div class="card-title">
          <el-icon><DocumentChecked /></el-icon>
          <span>简历解析结果</span>

          <el-tag type="success">解析成功</el-tag>

          <el-tag
            v-if="resumeResult.is_duplicate"
            type="info"
          >
            已存在的简历
          </el-tag>
        </div>
      </template>

      <el-descriptions :column="2" border>
        <el-descriptions-item label="文件名称">
          {{ resumeResult.filename }}
        </el-descriptions-item>

        <el-descriptions-item label="文本长度">
          {{ resumeResult.length }} 字符
        </el-descriptions-item>

        <el-descriptions-item label="保存状态" :span="2">
          {{ resumeResult.message }}
        </el-descriptions-item>
      </el-descriptions>

      <div class="text-title">
        <span>简历文本内容</span>

        <el-button
          text
          type="primary"
          @click="copyResumeText"
        >
          复制文本
        </el-button>
      </div>

      <el-input
        v-model="resumeResult.resume_text"
        type="textarea"
        :rows="16"
        readonly
        resize="vertical"
      />

      <div class="result-actions">
        <el-button
          type="primary"
          :loading="creatingSession"
          :disabled="creatingSession"
          @click="createInterviewSession"
        >
          创建 AI 面试
        </el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage } from 'element-plus'

import {
  Upload,
  DocumentAdd,
  Document,
  DocumentChecked,
  FolderOpened
} from '@element-plus/icons-vue'

const fileInput = ref(null)
const router = useRouter()

const creatingSession = ref(false)
const selectedFile = ref(null)
const loading = ref(false)
const resumeResult = ref(null)

// 拖拽状态
const isDragging = ref(false)
let dragCounter = 0

// ==========================================
// 一、选择文件
// ==========================================

// 打开文件选择窗口
function selectFile() {
  if (loading.value || creatingSession.value) return

  fileInput.value?.click()
}

// 文件选择后的处理
function handleFileChange(event) {
  const file = event.target.files?.[0]

  if (file) {
    handleSelectedFile(file)
  }

  // 清空 input，保证再次选择同一个文件也能触发 change
  event.target.value = ''
}

// 统一处理选择和拖拽进入的文件
function handleSelectedFile(file) {
  if (loading.value || creatingSession.value) return

  const fileName = file.name.toLowerCase()

  const isValidType =
    fileName.endsWith('.pdf') ||
    fileName.endsWith('.docx')

  if (!isValidType) {
    ElMessage.error('仅支持 PDF 和 DOCX 格式')
    return
  }

  if (file.size > 10 * 1024 * 1024) {
    ElMessage.error('文件大小不能超过 10MB')
    return
  }

  if (file.size === 0) {
    ElMessage.error('文件内容为空，请重新选择')
    return
  }

  selectedFile.value = file
  resumeResult.value = null

  ElMessage.success('简历文件已选择')
}

// ==========================================
// 二、拖拽上传
// ==========================================

// 拖拽文件进入区域
function handleDragEnter(event) {
  if (loading.value || creatingSession.value) return

  if (!event.dataTransfer?.types?.includes('Files')) return

  dragCounter++
  isDragging.value = true
}

// 拖拽文件在区域内移动
function handleDragOver(event) {
  if (loading.value || creatingSession.value) return

  event.dataTransfer.dropEffect = 'copy'
  isDragging.value = true
}

// 拖拽文件离开区域
function handleDragLeave() {
  if (loading.value || creatingSession.value) return

  dragCounter--

  if (dragCounter <= 0) {
    dragCounter = 0
    isDragging.value = false
  }
}

// 将文件释放到上传区域
function handleDrop(event) {
  dragCounter = 0
  isDragging.value = false

  if (loading.value || creatingSession.value) return

  const files = event.dataTransfer?.files

  if (!files || files.length === 0) {
    ElMessage.warning('请拖入有效的简历文件')
    return
  }

  if (files.length > 1) {
    ElMessage.warning('一次只能上传一份简历，请重新选择')
    return
  }

  handleSelectedFile(files[0])
}

// ==========================================
// 三、移除文件
// ==========================================

function clearFile() {
  selectedFile.value = null
  resumeResult.value = null

  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

// ==========================================
// 四、上传并解析简历
// ==========================================

async function uploadResume() {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择简历文件')
    return
  }

  const formData = new FormData()
  formData.append('file', selectedFile.value)

  loading.value = true

  try {
    const response = await axios.post(
      '/api/resume/parse',
      formData
    )

    resumeResult.value = response.data

    ElMessage.success(
      response.data.message || '简历解析成功'
    )

  } catch (error) {
    console.error('简历上传失败：', error)

    ElMessage.error(
      error.response?.data?.detail ||
      error.message ||
      '上传失败，请检查后端服务'
    )

  } finally {
    loading.value = false
  }
}

// ==========================================
// 五、复制解析文本
// ==========================================

async function copyResumeText() {
  try {
    await navigator.clipboard.writeText(
      resumeResult.value.resume_text
    )

    ElMessage.success('简历文本已复制')

  } catch {
    ElMessage.error('复制失败，请手动复制')
  }
}

// ==========================================
// 六、根据简历创建 AI 面试会话
// ==========================================

async function createInterviewSession() {
  if (!resumeResult.value?.resume_text) {
    ElMessage.warning('请先成功解析一份简历')
    return
  }

  if (!resumeResult.value?.resume_id) {
    ElMessage.error('未获取到简历档案编号，请重新上传简历')
    return
  }

  creatingSession.value = true

  try {
    const response = await axios.post('/api/session', {
      resume_id: resumeResult.value.resume_id,
      resume_text: resumeResult.value.resume_text
    })

    const data = response.data

    // 保存首次面试问题，供面试页面读取
    sessionStorage.setItem(
      `interview_${data.session_id}`,
      JSON.stringify({
        filename: resumeResult.value.filename,
        resume_id: resumeResult.value.resume_id,
        answer: data.answer,
        stage: data.stage,
        stage_name: data.stage_name
      })
    )

    ElMessage.success('面试会话创建成功')

    // 跳转到候选人面试页面
    router.push(`/interview/${data.session_id}`)

  } catch (error) {
    console.error('创建面试会话失败：', error)

    ElMessage.error(
      error.response?.data?.detail ||
      '创建面试会话失败，请检查后端服务'
    )

  } finally {
    creatingSession.value = false
  }
}
</script>

<style scoped>
.resume-page {
  width: 100%;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h2 {
  margin: 0 0 8px;
  font-size: 24px;
  color: #303133;
}

.page-header p {
  margin: 0;
  font-size: 14px;
  color: #909399;
}

.upload-card,
.result-card {
  border: none;
  border-radius: 10px;
  margin-bottom: 24px;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 600;
}

/* 上传区域 */
.upload-area {
  min-height: 320px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #f8fafc;
  border: 2px dashed #c0c4cc;
  border-radius: 10px;
  padding: 30px;
  transition: all 0.2s ease;
}

/* 拖拽悬停效果 */
.upload-area.is-dragging {
  background: #ecf5ff;
  border-color: #409eff;
  border-style: solid;
  transform: scale(1.005);
}

.upload-icon {
  color: #409eff;
  transition: transform 0.2s ease;
}

.upload-area.is-dragging .upload-icon {
  transform: translateY(-6px);
}

.upload-area h3 {
  margin: 16px 0 8px;
  color: #303133;
  font-size: 18px;
}

.upload-area p {
  color: #909399;
  font-size: 13px;
  margin-bottom: 20px;
}

.upload-actions {
  display: flex;
  justify-content: center;
}

.drag-tip {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 16px;
  font-size: 12px;
  color: #909399;
}

/* 已选择文件 */
.selected-file {
  display: flex;
  align-items: center;
  gap: 10px;
  max-width: 100%;
  margin-top: 22px;
  padding: 10px 14px;
  background: #ffffff;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  color: #606266;
  font-size: 14px;
}

.file-icon {
  flex-shrink: 0;
  color: #409eff;
  font-size: 18px;
}

.file-name {
  max-width: 400px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.upload-button {
  margin-top: 24px;
  min-width: 140px;
}

/* 解析结果 */
.text-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 24px 0 12px;
  font-weight: 600;
}

.result-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}

@media (max-width: 768px) {
  .upload-area {
    padding: 20px 12px;
  }

  .file-name {
    max-width: 180px;
  }
}
</style>
