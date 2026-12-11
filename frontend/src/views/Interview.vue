
<template>
  <div class="interview-page">

    <!-- 右上角摄像头监控：仅本地实时预览，不录制、不上传 -->
    <div class="camera-monitor">
      <div class="camera-monitor-header">
        <span class="camera-monitor-title">
          <span class="camera-live-dot" :class="{ active: cameraStream }"></span>
          面试视频监控
        </span>
        <el-button
          size="small"
          text
          @click="toggleCamera"
        >
          {{ cameraStream ? '关闭' : '开启' }}
        </el-button>
      </div>

      <div class="camera-preview">
        <video
          v-if="cameraStream"
          ref="cameraVideo"
          class="camera-video"
          autoplay
          muted
          playsinline
        ></video>

        <div v-else class="camera-placeholder">
          <el-icon class="camera-placeholder-icon"><VideoCamera /></el-icon>
          <span>{{ cameraStatus }}</span>
        </div>
      </div>

      <div class="camera-monitor-footer">
        <span>{{ cameraStream ? '摄像头已开启' : '未开启视频' }}</span>
        <span>面试过程中请保持摄像头开启</span>
      </div>
    </div>

    <!-- 页面标题 -->
    <div class="page-header">
      <h2>AI 智能面试官</h2>
      <span class="page-subtitle">
        {{ completed ? '本次面试已结束' : '欢迎参加本次面试' }}
      </span>
    </div>

    <!-- 面试主体 -->
    <el-card shadow="never" class="interview-card">

      <!-- AI 虚拟头像 -->
      <div class="ai-avatar-section">

        <div class="avatar-wrapper">
          <img
            class="ai-avatar-image"
            src="/images/ai-avatar.png"
            alt="AI 面试官"
          />

          <!-- SVG 绘制眼睛和嘴巴 -->
          <svg
            class="avatar-face"
            viewBox="0 0 512 512"
            xmlns="http://www.w3.org/2000/svg"
          >
            <!-- 左眼 -->
            <rect
              x="169"
              y="207"
              width="16"
              height="43"
              rx="8"
              fill="#35E9FF"
            />

            <!-- 右眼 -->
            <rect
              x="328"
              y="207"
              width="16"
              height="43"
              rx="8"
              fill="#35E9FF"
            />

            <!-- 眼睛光晕 -->
            <rect
              x="169"
              y="207"
              width="16"
              height="43"
              rx="8"
              fill="#35E9FF"
              opacity="0.25"
              filter="url(#eyeGlow)"
            />

            <rect
              x="328"
              y="207"
              width="16"
              height="43"
              rx="8"
              fill="#35E9FF"
              opacity="0.25"
              filter="url(#eyeGlow)"
            />

            <!-- 微笑嘴巴 -->
            <path
              d="M 248 267 Q 256 274 264 267"
              fill="none"
              stroke="#35E9FF"
              stroke-width="4"
              stroke-linecap="round"
            />

            <!-- SVG 光晕 -->
            <defs>
              <filter
                id="eyeGlow"
                x="-100%"
                y="-100%"
                width="300%"
                height="300%"
              >
                <feGaussianBlur stdDeviation="7" />
              </filter>
            </defs>
          </svg>
        </div>

        <h3>AI 面试官</h3>

        <p class="avatar-description">
          {{ avatarStatus }}
        </p>

        <!-- AI 语音控制 -->
        <div class="ai-voice-panel">

          <div class="voice-wave" :class="{ active: isSpeaking }">
            <span v-for="n in 5" :key="n"></span>
          </div>

          <span class="voice-status">
            {{ ttsStatus }}
          </span>

          <el-button
            type="primary"
            round
            plain
            :disabled="!currentAIText || sending"
            :loading="isGeneratingSpeech"
            @click="replayAI"
          >
            <el-icon><VideoPlay /></el-icon>
            重播问题
          </el-button>

        </div>

      </div>

      <el-divider />

      <!-- 候选人回答区域 -->
      <div v-if="!completed" class="answer-section">

        <div class="answer-header">
          <div>
            <h3>请回答面试问题</h3>
            <p>可以通过语音回答，系统会自动转换为文字</p>
          </div>
        </div>

        <!-- ASR 状态 -->
        <div class="asr-status">

          <span>
            <el-icon><Microphone /></el-icon>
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

        <!-- 候选人回答输入框 -->
        <el-input
          v-model="inputText"
          type="textarea"
          :rows="5"
          resize="none"
          placeholder="请在这里输入回答，或者点击下方麦克风进行语音回答..."
          :disabled="sending || isTranscribing"
        />

        <!-- 输入操作 -->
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
              录音结束后自动识别
            </span>

          </div>

          <el-button
            type="primary"
            size="large"
            :loading="sending"
            :disabled="
              !inputText.trim() ||
              sending ||
              isRecognizing ||
              isTranscribing
            "
            @click="sendMessage"
          >
            {{ sending ? 'AI 正在思考' : '发送回答' }}
            <el-icon><Promotion /></el-icon>
          </el-button>

        </div>

      </div>

      <!-- 面试结束 -->
      <div v-else class="finished-section">

        <el-icon class="finished-icon">
          <CircleCheck />
        </el-icon>

        <h3>恭喜你，已完成本次面试</h3>

        <p>AI 已完成本次面试流程</p>

        <el-button
          type="primary"
          size="large"
          @click="goToReport"
        >
          查看面试报告
        </el-button>

      </div>

    </el-card>

  </div>
</template>

<script setup>
import {
  ref,
  nextTick,
  onMounted,
  onBeforeUnmount
} from 'vue'

import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage } from 'element-plus'

import {
  Microphone,
  VideoPlay,
  VideoPause,
  Promotion,
  CircleCheck,
  VideoCamera
} from '@element-plus/icons-vue'

// ==========================================
// 一、页面基础状态
// ==========================================

const route = useRoute()
const router = useRouter()

const sessionId = route.params.sessionId

const sessionData = ref({})

const inputText = ref('')

const sending = ref(false)

const completed = ref(false)

const totalTurns = ref(0)

const summary = ref(null)

// 当前 AI 问题的原始文字
// 仅供 TTS 使用，不在页面展示
const currentAIText = ref('')

// ==========================================
// 二、AI 头像和语音状态
// ==========================================

const ttsStatus = ref('等待 AI 提问')

const avatarStatus = ref('你好，我是你的 AI 面试官')

// ==========================================
// 摄像头监控：仅本地预览，不录制、不上传
// ==========================================

const cameraVideo = ref(null)
const cameraStream = ref(null)
const cameraStatus = ref('等待开启摄像头')

async function startCamera() {
  if (cameraStream.value) return

  if (!navigator.mediaDevices?.getUserMedia) {
    cameraStatus.value = '当前浏览器不支持摄像头'
    ElMessage.warning('当前浏览器不支持摄像头访问')
    return
  }

  cameraStatus.value = '正在请求摄像头权限...'

  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      video: {
        width: { ideal: 640 },
        height: { ideal: 480 },
        facingMode: 'user'
      },
      audio: false
    })

    // 页面可能在权限请求期间已经离开
    if (isUnmounting) {
      stream.getTracks().forEach(track => track.stop())
      return
    }

    cameraStream.value = stream
    cameraStatus.value = '摄像头已开启'

    await nextTick()

    if (cameraVideo.value) {
      cameraVideo.value.srcObject = stream
      await cameraVideo.value.play().catch(error => {
        console.warn('摄像头预览自动播放失败：', error)
      })
    }
  } catch (error) {
    console.error('启动摄像头失败：', error)

    if (error.name === 'NotAllowedError' || error.name === 'PermissionDeniedError') {
      cameraStatus.value = '摄像头权限已被拒绝'
      ElMessage.warning('请在浏览器地址栏中允许摄像头权限，然后重新开启监控')
    } else if (error.name === 'NotFoundError' || error.name === 'DevicesNotFoundError') {
      cameraStatus.value = '未检测到摄像头设备'
      ElMessage.warning('未检测到可用摄像头设备')
    } else if (error.name === 'NotReadableError' || error.name === 'TrackStartError') {
      cameraStatus.value = '摄像头可能正被其他程序占用'
      ElMessage.warning('摄像头无法启动，请检查是否被其他程序占用')
    } else {
      cameraStatus.value = '摄像头启动失败'
      ElMessage.error('摄像头启动失败，请检查浏览器权限和设备状态')
    }
  }
}

function stopCamera() {
  if (cameraStream.value) {
    cameraStream.value.getTracks().forEach(track => track.stop())
    cameraStream.value = null
  }

  if (cameraVideo.value) {
    cameraVideo.value.srcObject = null
  }

  cameraStatus.value = '监控已关闭'
}

function toggleCamera() {
  if (cameraStream.value) {
    stopCamera()
  } else {
    startCamera()
  }
}

// 是否正在播放 AI 语音
const isSpeaking = ref(false)

// 是否正在生成语音
const isGeneratingSpeech = ref(false)

// ==========================================
// 三、ASR 语音识别状态
// ==========================================

const asrStatus = ref('可以使用麦克风进行语音回答')

const isRecognizing = ref(false)

const isTranscribing = ref(false)

const recordingSupported = !!(
  navigator.mediaDevices?.getUserMedia &&
  window.MediaRecorder
)

let mediaRecorder = null

let mediaStream = null

let audioChunks = []

let recognitionBaseText = ''

let isUnmounting = false

// ==========================================
// 四、ASR：开始录音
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
    mediaStream = await navigator.mediaDevices.getUserMedia({
      audio: true
    })

    if (isUnmounting) {
      releaseMediaStream()
      return
    }

    const candidates = [
      'audio/webm;codecs=opus',
      'audio/webm',
      'audio/mp4'
    ]

    const mimeType = candidates.find(type =>
      MediaRecorder.isTypeSupported(type)
    )

    mediaRecorder = new MediaRecorder(
      mediaStream,
      mimeType ? { mimeType } : {}
    )

    audioChunks = []

    recognitionBaseText = inputText.value

    mediaRecorder.ondataavailable = (event) => {
      if (event.data && event.data.size > 0) {
        audioChunks.push(event.data)
      }
    }

    mediaRecorder.onstop = async () => {
      const blob = new Blob(audioChunks, {
        type: mediaRecorder.mimeType || 'audio/webm'
      })

      releaseMediaStream()

      if (isUnmounting) return

      if (!blob.size) {
        isRecognizing.value = false
        asrStatus.value = '没有录制到有效音频'

        ElMessage.warning('没有录制到有效音频')
        return
      }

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

    ElMessage.error('无法启动录音，请检查麦克风权限')
  }
}

// ==========================================
// 五、ASR：停止录音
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

// 释放麦克风
function releaseMediaStream() {
  if (mediaStream) {
    mediaStream.getTracks().forEach(track => {
      track.stop()
    })

    mediaStream = null
  }
}

// ==========================================
// 六、ASR：上传音频并接收 SSE
// ==========================================

async function uploadAndRecognize(blob) {
  if (isUnmounting) return

  isTranscribing.value = true

  asrStatus.value = '正在上传并识别音频...'

  try {
    const formData = new FormData()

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

    while (true) {
      const { value, done } = await reader.read()

      if (done) break

      buffer += decoder.decode(value, {
        stream: true
      })

      buffer = buffer.replace(/\r\n/g, '\n')

      const events = buffer.split('\n\n')

      buffer = events.pop() || ''

      for (const eventText of events) {
        if (eventText.trim()) {
          processSSEEvent(eventText)
        }
      }
    }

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
// 七、TTS：语音合成与播放
// ==========================================

const currentAudio = ref(null)

const currentAudioUrl = ref('')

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

  isSpeaking.value = false
}

function stopSpeech() {
  cleanupAudio()

  ttsStatus.value = '语音播放已停止'
}

// 根据文字生成 AI 语音
async function speakText(text) {
  if (!text || isUnmounting) return

  cleanupAudio()

  isGeneratingSpeech.value = true

  ttsStatus.value = '正在生成 AI 语音...'

  avatarStatus.value = '正在准备语音...'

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

    const audioUrl = URL.createObjectURL(blob)

    const audio = new Audio(audioUrl)

    currentAudio.value = audio

    currentAudioUrl.value = audioUrl

    audio.onplay = () => {
      isSpeaking.value = true

      ttsStatus.value = 'AI 正在语音提问...'

      avatarStatus.value = '正在与你交流...'
    }

    audio.onended = () => {
      isSpeaking.value = false

      ttsStatus.value = '提问完成，可以开始回答'

      avatarStatus.value = '请开始回答吧'

      cleanupAudio()
    }

    audio.onerror = () => {
      isSpeaking.value = false

      ttsStatus.value = '语音播放失败'

      avatarStatus.value = '请点击重播再次收听'

      cleanupAudio()
    }

    await audio.play()

  } catch (error) {
    console.error('TTS 语音播放失败：', error)

    if (!isUnmounting) {
      ttsStatus.value = '语音生成或播放失败'

      avatarStatus.value = '请点击重播再次收听'

      ElMessage.error(
        error.message || '语音合成失败，请稍后重试'
      )
    }

  } finally {
    isGeneratingSpeech.value = false
  }
}

// 自动播放 AI 问题
function playAIQuestion(text) {
  if (!text) return

  currentAIText.value = text

  speakText(text)
}

// 重播当前 AI 问题
function replayAI() {
  if (!currentAIText.value) return

  speakText(currentAIText.value)
}

// ==========================================
// 八、初始化面试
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

    // 进入有效面试会话后，自动请求摄像头权限
    startCamera()

    // 获取 AI 第一条问题
    if (data.answer) {
      playAIQuestion(data.answer)
    }

  } catch (error) {
    console.error('读取面试信息失败：', error)

    ElMessage.error('面试信息读取失败')
  }
})

// ==========================================
// 九、发送候选人回答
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

  // 停止上一条 AI 语音
  stopSpeech()

  inputText.value = ''

  sending.value = true

  avatarStatus.value = '正在思考你的回答...'

  try {
    const response = await axios.post('/api/chat', {
      session_id: sessionId,
      message: message
    })

    const data = response.data

    // 更新轮数
    totalTurns.value =
      data.total_turns ?? totalTurns.value + 1

    // 获取 AI 新问题
    if (data.answer) {
      playAIQuestion(data.answer)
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

    // 请求失败时恢复候选人输入
    inputText.value = message

    avatarStatus.value = '请重新发送你的回答'

    ElMessage.error(
      error.response?.data?.detail ||
      '发送失败，请检查网络或后端服务'
    )

  } finally {
    sending.value = false
  }
}

// ==========================================
// 十、进入面试报告
// ==========================================

function goToReport() {
  stopSpeech()

  router.push(`/report/${sessionId}`)
}

// ==========================================
// 十一、页面销毁时释放资源
// ==========================================

onBeforeUnmount(() => {
  isUnmounting = true

  if (
    mediaRecorder &&
    mediaRecorder.state !== 'inactive'
  ) {
    mediaRecorder.stop()
  }

  releaseMediaStream()

  stopCamera()

  cleanupAudio()
})
</script>

<style scoped>
/* ==========================================
   页面整体
========================================== */

.interview-page {
  width: 100%;
  max-width: 1100px;
  margin: 0 auto;
  padding-bottom: 30px;
}

/* ==========================================
   右上角摄像头监控窗口
========================================== */

.camera-monitor {
  position: fixed;
  top: 92px;
  right: 24px;
  z-index: 1000;
  width: 240px;
  padding: 10px;
  background: #ffffff;
  border: 1px solid #e4e7ed;
  border-radius: 12px;
  box-shadow: 0 4px 18px rgba(0, 0, 0, 0.12);
}

.camera-monitor-header,
.camera-monitor-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.camera-monitor-header {
  margin-bottom: 8px;
}

.camera-monitor-title {
  display: flex;
  align-items: center;
  gap: 7px;
  color: #303133;
  font-size: 13px;
  font-weight: 600;
}

.camera-live-dot {
  width: 8px;
  height: 8px;
  flex: 0 0 8px;
  border-radius: 50%;
  background: #c0c4cc;
}

.camera-live-dot.active {
  background: #67c23a;
  box-shadow: 0 0 0 3px rgba(103, 194, 58, 0.14);
}

.camera-preview {
  width: 100%;
  aspect-ratio: 4 / 3;
  overflow: hidden;
  border-radius: 8px;
  background: #20242b;
}

.camera-video {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  transform: scaleX(-1);
}

.camera-placeholder {
  display: flex;
  width: 100%;
  height: 100%;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px;
  box-sizing: border-box;
  color: #dcdfe6;
  text-align: center;
  font-size: 12px;
}

.camera-placeholder-icon {
  font-size: 28px;
  color: #a8abb2;
}

.camera-monitor-footer {
  margin-top: 8px;
  color: #909399;
  font-size: 10px;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
}

.page-header h2 {
  margin: 0;
  color: #303133;
  font-size: 24px;
  font-weight: 600;
}

.page-subtitle {
  color: #909399;
  font-size: 13px;
}

/* ==========================================
   面试主体卡片
========================================== */

.interview-card {
  border: none;
  border-radius: 16px;
  min-height: 600px;
  overflow: hidden;
}

/* ==========================================
   AI 头像区域
========================================== */

.ai-avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24px 20px 20px;
}

.avatar-wrapper {
  width: 270px;
  height: 270px;
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
}

.ai-avatar-image {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}

.avatar-face {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

/* 头像名称 */

.ai-avatar-section h3 {
  margin: 12px 0 6px;
  font-size: 20px;
  color: #303133;
  font-weight: 600;
}

.avatar-description {
  margin: 0;
  color: #909399;
  font-size: 13px;
}

/* ==========================================
   AI 语音控制区
========================================== */

.ai-voice-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 18px;
  margin-top: 24px;
  flex-wrap: wrap;
}

.voice-status {
  color: #606266;
  font-size: 13px;
}

/* 语音波形 */

.voice-wave {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 30px;
  gap: 4px;
}

.voice-wave span {
  width: 4px;
  height: 8px;
  border-radius: 5px;
  background: #36c9ed;
}

.voice-wave.active span {
  animation: voice-wave-animation 0.7s ease-in-out infinite alternate;
}

.voice-wave.active span:nth-child(2) {
  animation-delay: 0.15s;
}

.voice-wave.active span:nth-child(3) {
  animation-delay: 0.3s;
}

.voice-wave.active span:nth-child(4) {
  animation-delay: 0.2s;
}

.voice-wave.active span:nth-child(5) {
  animation-delay: 0.4s;
}

@keyframes voice-wave-animation {
  from {
    height: 6px;
  }

  to {
    height: 25px;
  }
}

/* ==========================================
   分割线
========================================== */

:deep(.el-divider) {
  margin: 24px 0;
  border-color: #ebeef5;
}

/* ==========================================
   候选人回答区域
========================================== */

.answer-section {
  padding: 4px 16px 18px;
}

.answer-header {
  margin-bottom: 20px;
}

.answer-header h3 {
  margin: 0 0 8px;
  font-size: 17px;
  color: #303133;
}

.answer-header p {
  margin: 0;
  font-size: 13px;
  color: #909399;
}

/* ASR 状态 */

.asr-status {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  font-size: 13px;
  color: #909399;
}

.asr-status span {
  display: flex;
  align-items: center;
  gap: 6px;
}

/* 输入框 */

:deep(.el-textarea__inner) {
  border-radius: 10px;
  padding: 14px;
  font-size: 14px;
  line-height: 1.8;
}

/* 输入操作栏 */

.input-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-top: 18px;
}

.input-tools {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.input-tip {
  font-size: 12px;
  color: #a8abb2;
}

/* ==========================================
   面试结束
========================================== */

.finished-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 45px 20px 55px;
}

.finished-icon {
  font-size: 58px;
  color: #67c23a;
}

.finished-section h3 {
  margin: 20px 0 8px;
  font-size: 20px;
  color: #303133;
}

.finished-section p {
  color: #909399;
  font-size: 14px;
  margin-bottom: 24px;
}

/* ==========================================
   移动端适配
========================================== */

@media (max-width: 768px) {
  .camera-monitor {
    top: 76px;
    right: 10px;
    width: 160px;
    padding: 7px;
  }

  .camera-monitor-footer {
    font-size: 9px;
  }

  .page-header {
    align-items: flex-start;
    flex-direction: column;
    gap: 8px;
  }

  .avatar-wrapper {
    width: 220px;
    height: 220px;
  }

  .ai-voice-panel {
    gap: 12px;
  }

  .answer-section {
    padding-left: 4px;
    padding-right: 4px;
  }

  .input-footer {
    align-items: flex-start;
    flex-direction: column;
  }

  .input-footer > .el-button {
    width: 100%;
  }
}
</style>
