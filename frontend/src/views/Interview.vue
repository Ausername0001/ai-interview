
<template>
  <div class="interview-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <div>
        <h2>AI 面试</h2>
        <p>基于候选人简历开展智能面试</p>
      </div>

      <el-tag :type="completed ? 'success' : 'primary'">
        {{ completed ? '面试已结束' : '面试进行中' }}
      </el-tag>
    </div>

    <el-row :gutter="20">
      <!-- 左侧面试信息 -->
      <el-col :span="6">
        <el-card shadow="never" class="info-card">
          <h3>面试信息</h3>

          <div class="info-item">
            <span>简历文件</span>
            <p>{{ sessionData.filename || '未提供' }}</p>
          </div>

          <el-divider />

          <div class="info-item">
            <span>当前阶段</span>
            <p>{{ sessionData.stage_name || '开场与自我介绍' }}</p>
          </div>

          <el-divider />

          <div class="info-item">
            <span>对话轮数</span>
            <p>{{ totalTurns }}</p>
          </div>

          <el-divider />

          <div class="info-item">
            <span>会话 ID</span>
            <p class="session-id">{{ sessionId }}</p>
          </div>

          <el-divider />

          <!-- 语音设置 -->
          <h3>语音设置</h3>

          <div class="voice-setting">
            <div class="voice-setting-header">
              <span>自动朗读 AI 回复</span>
              <el-switch v-model="autoSpeak" />
            </div>

            <div class="voice-status">
              {{ ttsStatus }}
            </div>

            <el-button
              class="stop-voice-btn"
              size="small"
              plain
              @click="stopSpeech"
            >
              停止播放
            </el-button>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧对话区域 -->
      <el-col :span="18">
        <el-card shadow="never" class="chat-card">
          <template #header>
            <div class="chat-header">
              <span>面试对话</span>
              <span class="chat-tip">AI 面试官</span>
            </div>
          </template>

          <!-- 对话消息 -->
          <div class="chat-messages">
            <div
              v-for="(item, index) in messages"
              :key="index"
              class="message"
              :class="item.role"
            >
              <div class="avatar">
                {{ item.role === 'ai' ? 'AI' : '我' }}
              </div>

              <div class="message-content">
                <div class="message-name">
                  {{ item.role === 'ai' ? 'AI 面试官' : '候选人' }}
                </div>

                <div class="message-bubble">
                  {{ item.content }}
                </div>

                <!-- AI 消息单独朗读 -->
                <div
                  v-if="item.role === 'ai'"
                  class="message-actions"
                >
                  <el-button
                    link
                    type="primary"
                    size="small"
                    @click="speakText(item.content)"
                  >
                    <el-icon><VideoPlay /></el-icon>
                    朗读
                  </el-button>
                </div>
              </div>
            </div>

            <div v-if="sending" class="loading-tip">
              <el-icon class="is-loading"><Loading /></el-icon>
              AI 正在思考，请稍候...
            </div>
          </div>

          <!-- 面试结束提示 -->
          <el-alert
            v-if="completed"
            title="本次面试已结束"
            description="AI 已完成面试流程，可以进入面试报告模块查看结果。"
            type="success"
            show-icon
            :closable="false"
          />

          <!-- 输入区域 -->
          <div v-if="!completed" class="input-area">
            <!-- 语音识别状态 -->
            <div class="asr-status">
              <span>
                <el-icon>
                  <Microphone />
                </el-icon>
                {{ asrStatus }}
              </span>

              <el-tag
                v-if="isRecognizing"
                type="danger"
                effect="light"
              >
                正在录音
              </el-tag>

              <el-tag
                v-else-if="isTranscribing"
                type="warning"
                effect="light"
              >
                正在识别
              </el-tag>
            </div>

            <el-input
              v-model="inputText"
              type="textarea"
              :rows="4"
              resize="none"
              placeholder="请输入你的回答，也可以点击下方麦克风进行语音回答"
              :disabled="sending || isTranscribing"
              @keydown.enter.exact.prevent="sendMessage"
            />

            <div class="input-footer">
              <div class="input-tools">
                <el-button
                  v-if="!isRecognizing"
                  type="success"
                  plain
                  :disabled="
                    sending ||
                    isTranscribing ||
                    !recordingSupported
                  "
                  @click="startRecognition"
                >
                  <el-icon><Microphone /></el-icon>
                  开始录音
                </el-button>

                <el-button
                  v-else
                  type="danger"
                  plain
                  @click="stopRecognition"
                >
                  <el-icon><VideoPause /></el-icon>
                  停止录音
                </el-button>

                <span class="input-tip">
                  录音结束后将自动识别，请检查文字再发送
                </span>
              </div>

              <el-button
                type="primary"
                :loading="sending"
                :disabled="
                  !inputText.trim() ||
                  sending ||
                  isRecognizing ||
                  isTranscribing
                "
                @click="sendMessage"
              >
                发送回答
                <el-icon><Promotion /></el-icon>
              </el-button>
            </div>
          </div>

          <!-- 面试结束操作 -->
          <div v-else class="finished-actions">
            <el-button type="primary" @click="goToReport">
              查看面试报告
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import {
  ref,
  onMounted,
  onBeforeUnmount
} from 'vue'

import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage } from 'element-plus'

import {
  Loading,
  Promotion,
  Microphone,
  VideoPlay,
  VideoPause
} from '@element-plus/icons-vue'

// ==========================================
// 一、页面基础状态
// ==========================================

const route = useRoute()
const router = useRouter()

const sessionId = route.params.sessionId

const sessionData = ref({
  filename: '',
  stage: '',
  stage_name: ''
})

const messages = ref([])
const inputText = ref('')
const sending = ref(false)
const completed = ref(false)
const totalTurns = ref(0)
const summary = ref(null)

// ==========================================
// 二、语音状态
// ==========================================

// 是否自动朗读 AI 回复
const autoSpeak = ref(true)

// TTS 状态
const ttsStatus = ref('语音服务已就绪')

// ASR 状态
const asrStatus = ref('可以使用麦克风进行语音回答')

// 是否正在录音
const isRecognizing = ref(false)

// 是否正在上传和识别
const isTranscribing = ref(false)

// 浏览器录音能力检测
const recordingSupported = !!(
  navigator.mediaDevices?.getUserMedia &&
  window.MediaRecorder
)

// 录音相关变量
let mediaRecorder = null
let mediaStream = null
let audioChunks = []

// 录音前已有的文字
let recognitionBaseText = ''

// 页面是否正在卸载
let isUnmounting = false

// ==========================================
// 三、ASR：开始录音
// ==========================================

async function startRecognition() {
  if (!recordingSupported) {
    ElMessage.error('当前浏览器不支持录音功能')
    return
  }

  if (
    sending.value ||
    isTranscribing.value ||
    completed.value
  ) {
    return
  }

  try {
    // 请求麦克风权限
    mediaStream = await navigator.mediaDevices.getUserMedia({
      audio: true
    })

    if (isUnmounting) {
      releaseMediaStream()
      return
    }

    // 优先尝试 WebM/Opus
    const candidates = [
      'audio/webm;codecs=opus',
      'audio/webm',
      'audio/mp4'
    ]

    const mimeType = candidates.find(type =>
      MediaRecorder.isTypeSupported(type)
    )

    // 创建录音对象
    mediaRecorder = new MediaRecorder(
      mediaStream,
      mimeType ? { mimeType } : {}
    )

    audioChunks = []

    // 保留录音开始前的输入内容
    recognitionBaseText = inputText.value

    // 接收录音数据
    mediaRecorder.ondataavailable = (event) => {
      if (event.data && event.data.size > 0) {
        audioChunks.push(event.data)
      }
    }

    // 录音结束
    mediaRecorder.onstop = async () => {
      const blob = new Blob(audioChunks, {
        type: mediaRecorder.mimeType || 'audio/webm'
      })

      // 释放麦克风
      releaseMediaStream()

      if (isUnmounting) return

      if (!blob.size) {
        isRecognizing.value = false
        asrStatus.value = '没有录制到有效音频'
        ElMessage.warning('没有录制到有效音频')
        return
      }

      // 上传并识别
      await uploadAndRecognize(blob)
    }

    mediaRecorder.start()

    isRecognizing.value = true
    asrStatus.value = '正在录音，请开始说话...'

  } catch (error) {
    console.error('启动录音失败：', error)

    releaseMediaStream()

    isRecognizing.value = false
    asrStatus.value = '录音启动失败'

    ElMessage.error(
      '无法启动录音，请检查浏览器麦克风权限'
    )
  }
}

// ==========================================
// 四、ASR：停止录音
// ==========================================

function stopRecognition() {
  if (
    mediaRecorder &&
    mediaRecorder.state !== 'inactive'
  ) {
    isRecognizing.value = false
    asrStatus.value = '正在上传音频...'

    mediaRecorder.stop()
  }
}

// 释放麦克风资源
function releaseMediaStream() {
  if (mediaStream) {
    mediaStream.getTracks().forEach(track => {
      track.stop()
    })

    mediaStream = null
  }
}

// ==========================================
// 五、ASR：上传音频并接收 SSE
// ==========================================

async function uploadAndRecognize(blob) {
  if (isUnmounting) return

  isTranscribing.value = true
  asrStatus.value = '正在上传并识别音频...'

  try {
    const formData = new FormData()

    // 根据实际 MIME 类型设置文件名
    let extension = 'webm'

    if (blob.type.includes('mp4')) {
      extension = 'mp4'
    } else if (blob.type.includes('wav')) {
      extension = 'wav'
    }

    formData.append(
      'file',
      blob,
      `recording.${extension}`
    )

    // 请求后端 ASR 接口
    const response = await fetch('/api/speech/asr', {
      method: 'POST',
      body: formData
    })

    if (!response.ok) {
      let errorMessage = '语音识别请求失败'

      try {
        const data = await response.json()
        errorMessage = data.detail || errorMessage
      } catch {}

      throw new Error(errorMessage)
    }

    if (!response.body) {
      throw new Error('服务器没有返回识别数据')
    }

    const reader = response.body.getReader()
    const decoder = new TextDecoder('utf-8')

    let buffer = ''
    let recognizedText = ''

    // 处理单条 SSE 消息
    function processSSEEvent(eventText) {
      const lines = eventText.split('\n')

      const dataLines = lines
        .filter(line => line.startsWith('data:'))
        .map(line => line.slice(5).trimStart())

      if (dataLines.length === 0) return

      const data = dataLines.join('\n')

      if (data === '[DONE]') return

      const payload = JSON.parse(data)

      if (payload.error) {
        throw new Error(payload.error)
      }

      if (payload.text) {
        recognizedText += payload.text

        if (!isUnmounting) {
          inputText.value =
            recognitionBaseText + recognizedText
        }
      }
    }

    // 持续读取 SSE 数据
    while (true) {
      const { value, done } = await reader.read()

      if (done) break

      buffer += decoder.decode(value, {
        stream: true
      })

      // 兼容 CRLF 换行
      buffer = buffer.replace(/\r\n/g, '\n')

      const events = buffer.split('\n\n')

      // 最后一段可能还没有接收完整，暂时保留
      buffer = events.pop() || ''

      for (const eventText of events) {
        if (eventText.trim()) {
          processSSEEvent(eventText)
        }
      }
    }

    // 处理解码器剩余数据
    buffer += decoder.decode()
    buffer = buffer.replace(/\r\n/g, '\n')

    if (buffer.trim()) {
      processSSEEvent(buffer)
    }

    if (isUnmounting) return

    if (recognizedText) {
      asrStatus.value = '识别完成，请检查文字后发送'
    } else {
      asrStatus.value = '未识别到有效语音内容'
      ElMessage.warning('没有识别到语音内容')
    }

  } catch (error) {
    console.error('ASR 识别失败：', error)

    if (!isUnmounting) {
      asrStatus.value = '语音识别失败'

      ElMessage.error(
        error.message || '语音识别失败，请重试'
      )
    }

  } finally {
    isTranscribing.value = false
  }
}

// ==========================================
// 六、TTS：CosyVoice 语音合成
// ==========================================

const currentAudio = ref(null)
const currentAudioUrl = ref('')

// 释放当前音频资源
function cleanupAudio() {
  if (currentAudio.value) {
    currentAudio.value.onplay = null
    currentAudio.value.onended = null
    currentAudio.value.onerror = null
    currentAudio.value.pause()
    currentAudio.value = null
  }

  if (currentAudioUrl.value) {
    URL.revokeObjectURL(currentAudioUrl.value)
    currentAudioUrl.value = ''
  }
}

// 停止当前播放
function stopSpeech() {
  cleanupAudio()
  ttsStatus.value = '语音播放已停止'
}

// 生成并播放语音
async function speakText(text) {
  if (!text || isUnmounting) return

  // 停止上一次播放
  cleanupAudio()

  ttsStatus.value = '正在生成 AI 语音...'

  try {
    const response = await fetch('/api/speech/tts', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        text: text
      })
    })

    if (!response.ok) {
      let errorMessage = '语音合成失败'

      try {
        const data = await response.json()
        errorMessage = data.detail || errorMessage
      } catch {}

      throw new Error(errorMessage)
    }

    const blob = await response.blob()

    if (isUnmounting) return

    if (!blob.size) {
      throw new Error('语音合成结果为空')
    }

    // 创建浏览器音频 URL
    const audioUrl = URL.createObjectURL(blob)
    const audio = new Audio(audioUrl)

    currentAudio.value = audio
    currentAudioUrl.value = audioUrl

    audio.onplay = () => {
      ttsStatus.value = '正在播放 AI 语音...'
    }

    audio.onended = () => {
      ttsStatus.value = '语音播放完成'
      cleanupAudio()
    }

    audio.onerror = () => {
      ttsStatus.value = '语音播放失败'
      cleanupAudio()
    }

    // 开始播放
    await audio.play()

  } catch (error) {
    console.error('TTS 语音播放失败：', error)

    if (!isUnmounting) {
      ttsStatus.value = '语音生成或播放失败'

      ElMessage.error(
        error.message || '语音合成失败，请稍后重试'
      )
    }
  }
}

// AI 回复后自动朗读
function autoReadAIMessage(text) {
  if (autoSpeak.value && text) {
    speakText(text)
  }
}

// ==========================================
// 七、初始化面试页面
// ==========================================

onMounted(() => {
  if (!sessionId) {
    ElMessage.warning('缺少面试会话 ID')
    router.push('/resume')
    return
  }

  const savedData = sessionStorage.getItem(
    `interview_${sessionId}`
  )

  if (!savedData) {
    ElMessage.error('未找到面试会话信息，请重新创建面试')
    router.push('/resume')
    return
  }

  try {
    const data = JSON.parse(savedData)

    sessionData.value = data

    // 将 AI 的第一个问题加入聊天记录
    if (data.answer) {
      messages.value.push({
        role: 'ai',
        content: data.answer
      })

      // 自动朗读第一个问题
      autoReadAIMessage(data.answer)
    }

  } catch (error) {
    console.error('读取面试信息失败：', error)
    ElMessage.error('面试信息读取失败')
  }
})

// ==========================================
// 八、发送候选人回答
// ==========================================

async function sendMessage() {
  const message = inputText.value.trim()

  if (
    !message ||
    sending.value ||
    completed.value ||
    isRecognizing.value ||
    isTranscribing.value
  ) {
    return
  }

  // 停止之前可能正在播放的 AI 语音
  stopSpeech()

  // 显示候选人的回答
  messages.value.push({
    role: 'user',
    content: message
  })

  inputText.value = ''
  sending.value = true

  try {
    const response = await axios.post('/api/chat', {
      session_id: sessionId,
      message: message
    })

    const data = response.data

    // 更新面试阶段
    sessionData.value.stage =
      data.stage || sessionData.value.stage

    sessionData.value.stage_name =
      data.stage_name || sessionData.value.stage_name

    totalTurns.value =
      data.total_turns ?? totalTurns.value + 1

    // 显示 AI 的回复
    if (data.answer) {
      messages.value.push({
        role: 'ai',
        content: data.answer
      })

      // 自动朗读 AI 的回复
      autoReadAIMessage(data.answer)
    }

    // 判断面试是否结束
    if (data.completed) {
      completed.value = true
      summary.value = data.summary || null

      sessionStorage.setItem(
        `summary_${sessionId}`,
        JSON.stringify(summary.value)
      )

      ElMessage.success('面试已结束')
    }

  } catch (error) {
    console.error('发送回答失败：', error)

    // 请求失败时移除刚刚添加的回答
    messages.value.pop()
    inputText.value = message

    ElMessage.error(
      error.response?.data?.detail ||
      '发送失败，请检查网络或后端服务'
    )

  } finally {
    sending.value = false
  }
}

// ==========================================
// 九、进入面试报告页面
// ==========================================

function goToReport() {
  stopSpeech()
  router.push(`/report/${sessionId}`)
}

// ==========================================
// 十、页面销毁时释放资源
// ==========================================

onBeforeUnmount(() => {
  isUnmounting = true

  // 停止录音
  if (
    mediaRecorder &&
    mediaRecorder.state !== 'inactive'
  ) {
    mediaRecorder.stop()
  }

  // 释放麦克风
  releaseMediaStream()

  // 停止语音播放
  cleanupAudio()
})
</script>

<style scoped>
.interview-page {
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
  font-size: 14px;
  color: #909399;
}

.info-card,
.chat-card {
  border: none;
  border-radius: 10px;
}

.info-card h3 {
  margin: 0 0 24px;
  font-size: 16px;
}

.info-item span {
  color: #909399;
  font-size: 13px;
}

.info-item p {
  color: #303133;
  font-size: 14px;
  font-weight: 600;
  margin: 8px 0 0;
  word-break: break-all;
}

.session-id {
  font-size: 11px !important;
  font-weight: normal !important;
}

/* 语音设置 */
.voice-setting {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  margin-bottom: 20px;
  font-size: 14px;
  color: #606266;
}

.voice-setting-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.voice-status {
  font-size: 12px;
  color: #909399;
  margin-top: 12px;
  line-height: 1.6;
}

.stop-voice-btn {
  margin-top: 12px;
  width: 100%;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
}

.chat-tip {
  color: #909399;
  font-size: 12px;
  font-weight: normal;
}

.chat-messages {
  min-height: 360px;
  max-height: 520px;
  overflow-y: auto;
  padding: 10px 4px 24px;
}

.message {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.message.user {
  flex-direction: row-reverse;
}

.avatar {
  width: 38px;
  height: 38px;
  flex-shrink: 0;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #409eff;
  color: white;
  font-size: 13px;
  font-weight: bold;
}

.message.user .avatar {
  background: #67c23a;
}

.message-content {
  max-width: 80%;
}

.message-name {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
}

.message.user .message-name {
  text-align: right;
}

.message-bubble {
  padding: 14px 16px;
  border-radius: 8px;
  background: #f2f6fc;
  color: #303133;
  line-height: 1.8;
  white-space: pre-wrap;
  word-break: break-word;
}

.message.user .message-bubble {
  background: #ecf5ff;
}

.message-actions {
  margin-top: 5px;
}

.loading-tip {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #909399;
  font-size: 13px;
  padding: 12px;
}

/* 输入区域 */
.input-area {
  border-top: 1px solid #ebeef5;
  padding-top: 20px;
}

.asr-status {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  font-size: 13px;
  color: #909399;
}

.asr-status span {
  display: flex;
  align-items: center;
  gap: 6px;
}

.input-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 14px;
  gap: 12px;
}

.input-tools {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.input-tip {
  color: #909399;
  font-size: 12px;
}

.finished-actions {
  display: flex;
  justify-content: flex-end;
  padding-top: 20px;
}

@media (max-width: 768px) {
  .input-footer {
    align-items: flex-start;
    flex-direction: column;
  }

  .message-content {
    max-width: 88%;
  }
}
</style>
