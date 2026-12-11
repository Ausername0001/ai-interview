<template>
  <div class="interview-page">
    <!-- 底层流光弥散渐变背景 -->
    <div class="ambient-bg" aria-hidden="true">
      <span class="ambient-orb orb-cyan"></span>
      <span class="ambient-orb orb-purple"></span>
      <span class="ambient-orb orb-blue"></span>
    </div>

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
        <span>请保持正对镜头</span>
      </div>
    </div>

    <!-- 页面标题 -->
    <div class="page-header">
      <div class="header-title-group">
        <h2>AI 智能面试官</h2>
        <span v-if="!completed" class="session-badge">
          面试进行中
        </span>
      </div>
      <span class="page-subtitle">
        {{ completed ? '本次面试已结束' : '欢迎参加本次面试' }}
      </span>
    </div>

    <!-- 面试主体卡片 -->
    <el-card shadow="never" class="interview-card">
      <!-- 上半区：AI 虚拟头像舞台 -->
      <div class="ai-avatar-section" :class="{ 'is-speaking': isSpeaking }">
        <div class="avatar-stage">
          <!-- 径向呼吸光晕 -->
          <div
            class="stage-glow"
            :class="{ speaking: isSpeaking, thinking: sending }"
          ></div>

          <!-- AI 说话时的声波涟漪 -->
          <div class="stage-ripples" :class="{ active: isSpeaking }">
            <span></span>
            <span></span>
            <span></span>
          </div>

          <!-- 头像与五官容器（整体联动，确保五官位置不偏移） -->
          <div class="avatar-wrapper" :class="{ speaking: isSpeaking }">
            <img
              class="ai-avatar-image"
              src="/images/ai-avatar.png"
              alt="AI 面试官"
            />

            <!-- SVG 绘制眼睛和嘴巴 -->
            <svg
              class="avatar-face"
              :class="{ 'is-speaking': isSpeaking }"
              viewBox="0 0 512 512"
              xmlns="http://www.w3.org/2000/svg"
            >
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

                <filter
                  id="mouthGlow"
                  x="-100%"
                  y="-100%"
                  width="300%"
                  height="300%"
                >
                  <feGaussianBlur stdDeviation="5" />
                </filter>
              </defs>

              <!-- 左眼（本体 + 光晕统一分组以同步眨眼） -->
              <g class="eye-group eye-left">
                <rect
                  x="169"
                  y="207"
                  width="16"
                  height="43"
                  rx="8"
                  fill="#35E9FF"
                  opacity="0.35"
                  filter="url(#eyeGlow)"
                />
                <rect
                  x="169"
                  y="207"
                  width="16"
                  height="43"
                  rx="8"
                  fill="#35E9FF"
                />
              </g>

              <!-- 右眼（本体 + 光晕统一分组以同步眨眼） -->
              <g class="eye-group eye-right">
                <rect
                  x="328"
                  y="207"
                  width="16"
                  height="43"
                  rx="8"
                  fill="#35E9FF"
                  opacity="0.35"
                  filter="url(#eyeGlow)"
                />
                <rect
                  x="328"
                  y="207"
                  width="16"
                  height="43"
                  rx="8"
                  fill="#35E9FF"
                />
              </g>

              <!-- 说话时的动态嘴巴 -->
              <g v-if="isSpeaking" class="mouth-speaking-group">
                <rect
                  x="246"
                  y="263"
                  width="20"
                  height="12"
                  rx="6"
                  fill="#35E9FF"
                  opacity="0.45"
                  filter="url(#mouthGlow)"
                />
                <rect
                  x="246"
                  y="263"
                  width="20"
                  height="12"
                  rx="6"
                  fill="#35E9FF"
                />
              </g>

              <!-- 待机时的微笑嘴巴 -->
              <path
                v-else
                class="mouth-idle"
                d="M 248 267 Q 256 274 264 267"
                fill="none"
                stroke="#35E9FF"
                stroke-width="4"
                stroke-linecap="round"
              />
            </svg>
          </div>
        </div>

        <h3>AI 面试官</h3>

        <p class="avatar-description">
          {{ avatarStatus }}
        </p>

        <!-- AI 语音控制胶囊栏 -->
        <div class="ai-voice-panel" :class="{ speaking: isSpeaking }">
          <div class="voice-wave" :class="{ active: isSpeaking }">
            <span v-for="n in 5" :key="n"></span>
          </div>

          <span class="voice-status">
            {{ ttsStatus }}
          </span>

          <el-button
            type="primary"
            size="small"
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

      <!-- 柔和渐隐分割线 -->
      <div class="section-divider" aria-hidden="true"></div>

      <!-- 下半区：候选人回答区域 -->
      <div v-if="!completed" class="answer-section">
        <div class="answer-header">
          <div>
            <h3>请回答面试问题</h3>
            <p>支持直接文字输入，或点击麦克风进行语音作答</p>
          </div>

          <!-- ASR 状态胶囊 -->
          <div class="asr-status" :class="{ active: isRecognizing || isTranscribing }">
            <span>
              <el-icon><Microphone /></el-icon>
              {{ asrStatus }}
            </span>

            <el-tag
              v-if="isRecognizing"
              type="danger"
              effect="light"
              round
              size="small"
            >
              正在录音
            </el-tag>

            <el-tag
              v-else-if="isTranscribing"
              type="warning"
              effect="light"
              round
              size="small"
            >
              正在识别
            </el-tag>
          </div>
        </div>

        <!-- 候选人回答输入框 -->
        <div
          class="textarea-shell"
          :class="{
            'is-recording': isRecognizing,
            'is-transcribing': isTranscribing
          }"
        >
          <el-input
            v-model="inputText"
            type="textarea"
            :rows="5"
            resize="none"
            placeholder="请在这里输入回答，或点击下方「开始录音」进行语音回答..."
            :disabled="sending || isTranscribing"
          />
        </div>

        <!-- 输入操作栏 -->
        <div class="input-footer">
          <div class="input-tools">
            <el-button
              v-if="!isRecognizing"
              class="mic-btn"
              type="primary"
              plain
              round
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
              class="mic-btn recording"
              type="danger"
              round
              @click="stopRecognition"
            >
              <el-icon><VideoPause /></el-icon>
              停止录音
            </el-button>

            <span class="input-tip">
              {{ isRecognizing ? '点击停止后自动转换为文字' : '录音结束后自动识别填充' }}
            </span>
          </div>

          <el-button
            class="submit-btn"
            type="primary"
            size="large"
            round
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
        <div class="finished-icon-wrap">
          <el-icon class="finished-icon">
            <CircleCheck />
          </el-icon>
        </div>

        <h3>恭喜你，已完成本次面试</h3>

        <p>AI 已完成本次面试评估，点击下方查看详细反馈</p>

        <el-button
          class="submit-btn"
          type="primary"
          size="large"
          round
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
   一、页面整体与弥散渐变背景
========================================== */

.interview-page {
  position: relative;
  isolation: isolate;
  width: 100%;
  max-width: 920px;
  margin: 0 auto;
  padding: 6px 16px 36px;
  box-sizing: border-box;
}

.ambient-bg {
  position: fixed;
  inset: 0;
  z-index: -1;
  overflow: hidden;
  pointer-events: none;
  background: linear-gradient(180deg, #f4f7fc 0%, #eef3fb 55%, #f6f8fc 100%);
}

.ambient-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(85px);
  opacity: 0.55;
  animation: orb-drift 16s ease-in-out infinite alternate;
}

.orb-cyan {
  width: 460px;
  height: 460px;
  top: -80px;
  left: 14%;
  background: radial-gradient(circle, rgba(103, 232, 249, 0.55) 0%, rgba(103, 232, 249, 0) 72%);
}

.orb-purple {
  width: 520px;
  height: 520px;
  top: 120px;
  right: 8%;
  background: radial-gradient(circle, rgba(196, 181, 253, 0.52) 0%, rgba(196, 181, 253, 0) 72%);
  animation-delay: -5s;
}

.orb-blue {
  width: 480px;
  height: 480px;
  bottom: -100px;
  left: 28%;
  background: radial-gradient(circle, rgba(147, 197, 253, 0.48) 0%, rgba(147, 197, 253, 0) 72%);
  animation-delay: -10s;
}

@keyframes orb-drift {
  0% {
    transform: translate(0, 0) scale(1);
  }
  100% {
    transform: translate(24px, 18px) scale(1.06);
  }
}

/* ==========================================
   二、右上角摄像头监控窗口（磨砂质感）
========================================== */

.camera-monitor {
  position: fixed;
  top: 88px;
  right: 24px;
  z-index: 1000;
  width: 232px;
  padding: 10px;
  background: rgba(255, 255, 255, 0.82);
  -webkit-backdrop-filter: blur(16px);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.92);
  border-radius: 14px;
  box-shadow:
    0 10px 28px rgba(15, 23, 42, 0.07),
    0 2px 6px rgba(15, 23, 42, 0.03);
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
  color: #1e293b;
  font-size: 13px;
  font-weight: 600;
}

.camera-live-dot {
  width: 8px;
  height: 8px;
  flex: 0 0 8px;
  border-radius: 50%;
  background: #cbd5e1;
}

.camera-live-dot.active {
  background: #22c55e;
  box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.18);
}

.camera-preview {
  width: 100%;
  aspect-ratio: 4 / 3;
  overflow: hidden;
  border-radius: 9px;
  background: linear-gradient(145deg, #1e293b, #0f172a);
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
  color: #cbd5e1;
  text-align: center;
  font-size: 12px;
}

.camera-placeholder-icon {
  font-size: 26px;
  color: #94a3b8;
}

.camera-monitor-footer {
  margin-top: 8px;
  color: #64748b;
  font-size: 11px;
}

/* ==========================================
   三、顶部标题区
========================================== */

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.header-title-group {
  display: flex;
  align-items: center;
  gap: 12px;
}

.page-header h2 {
  margin: 0;
  color: #0f172a;
  font-size: 22px;
  font-weight: 600;
  letter-spacing: -0.01em;
}

.session-badge {
  display: inline-flex;
  align-items: center;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 500;
  color: #0284c7;
  background: rgba(224, 242, 254, 0.85);
  border: 1px solid rgba(125, 211, 252, 0.45);
}

.page-subtitle {
  color: #64748b;
  font-size: 13px;
}

/* ==========================================
   四、面试主体卡片（多层投影 + 高光边框）
========================================== */

.interview-card {
  background: rgba(255, 255, 255, 0.86);
  -webkit-backdrop-filter: blur(20px);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.95);
  border-radius: 22px;
  min-height: 600px;
  overflow: hidden;
  box-shadow:
    0 20px 48px rgba(15, 23, 42, 0.06),
    0 4px 14px rgba(56, 189, 248, 0.04),
    inset 0 1px 0 rgba(255, 255, 255, 1);
}

:deep(.interview-card .el-card__body) {
  padding: 0;
}

/* ==========================================
   五、AI 头像舞台区域 & 动态表情
========================================== */

.ai-avatar-section {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 32px 24px 28px;
  background: radial-gradient(
    circle at 50% 38%,
    rgba(224, 242, 254, 0.42) 0%,
    rgba(243, 232, 255, 0.2) 45%,
    rgba(255, 255, 255, 0) 75%
  );
}

.avatar-stage {
  position: relative;
  width: 260px;
  height: 260px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 径向呼吸光晕 */
.stage-glow {
  position: absolute;
  width: 215px;
  height: 215px;
  border-radius: 50%;
  background: radial-gradient(
    circle,
    rgba(53, 233, 255, 0.34) 0%,
    rgba(167, 139, 250, 0.22) 52%,
    rgba(56, 189, 248, 0) 76%
  );
  filter: blur(18px);
  animation: glow-breathe 4s ease-in-out infinite;
  pointer-events: none;
  transition: transform 0.4s ease, opacity 0.4s ease;
}

.stage-glow.speaking {
  background: radial-gradient(
    circle,
    rgba(53, 233, 255, 0.52) 0%,
    rgba(139, 92, 246, 0.28) 55%,
    rgba(56, 189, 248, 0) 78%
  );
  animation: glow-speaking 1.6s ease-in-out infinite alternate;
}

.stage-glow.thinking {
  background: radial-gradient(
    circle,
    rgba(168, 85, 247, 0.42) 0%,
    rgba(56, 189, 248, 0.25) 55%,
    rgba(168, 85, 247, 0) 78%
  );
  animation: glow-breathe 1.8s ease-in-out infinite;
}

@keyframes glow-breathe {
  0%, 100% {
    transform: scale(0.95);
    opacity: 0.72;
  }
  50% {
    transform: scale(1.06);
    opacity: 1;
  }
}

@keyframes glow-speaking {
  0% {
    transform: scale(1);
    opacity: 0.85;
  }
  100% {
    transform: scale(1.14);
    opacity: 1;
  }
}

/* 说话时的声波涟漪 */
.stage-ripples {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  pointer-events: none;
}

.stage-ripples span {
  position: absolute;
  width: 196px;
  height: 196px;
  border-radius: 50%;
  border: 1.5px solid rgba(53, 233, 255, 0.42);
  opacity: 0;
}

.stage-ripples.active span {
  animation: ripple-spread 2.4s cubic-bezier(0.22, 1, 0.36, 1) infinite;
}

.stage-ripples.active span:nth-child(2) {
  animation-delay: 0.8s;
}

.stage-ripples.active span:nth-child(3) {
  animation-delay: 1.6s;
}

@keyframes ripple-spread {
  0% {
    transform: scale(0.96);
    opacity: 0.65;
  }
  100% {
    transform: scale(1.42);
    opacity: 0;
  }
}

/* 头像容器（待机悬浮 + 说话微点头） */
.avatar-wrapper {
  width: 244px;
  height: 244px;
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
  animation: avatar-idle-float 4.5s ease-in-out infinite;
  filter: drop-shadow(0 14px 24px rgba(14, 116, 144, 0.14));
}

.avatar-wrapper.speaking {
  animation: avatar-speak-bob 1.1s ease-in-out infinite alternate;
}

@keyframes avatar-idle-float {
  0%, 100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-4px);
  }
}

@keyframes avatar-speak-bob {
  0% {
    transform: translateY(0px) scale(1);
  }
  100% {
    transform: translateY(-3px) scale(1.015);
  }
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

/* SVG 眼睛眨眼动画 */
.eye-group {
  transform-box: fill-box;
  transform-origin: center;
  animation: eye-blink-idle 4.8s ease-in-out infinite;
}

.avatar-face.is-speaking .eye-group {
  animation: eye-blink-speaking 2.6s ease-in-out infinite;
}

@keyframes eye-blink-idle {
  0%, 91%, 96%, 100% {
    transform: scaleY(1);
  }
  93.5% {
    transform: scaleY(0.08);
  }
}

@keyframes eye-blink-speaking {
  0%, 42%, 48%, 86%, 92%, 100% {
    transform: scaleY(0.95);
  }
  45% {
    transform: scaleY(0.08);
  }
  89% {
    transform: scaleY(0.1);
  }
}

/* SVG 说话嘴巴动画 */
.mouth-speaking-group {
  transform-box: fill-box;
  transform-origin: center;
  animation: mouth-talk 0.56s ease-in-out infinite;
}

@keyframes mouth-talk {
  0% {
    transform: scale(0.76, 0.34);
  }
  22% {
    transform: scale(1.05, 1.02);
  }
  44% {
    transform: scale(0.84, 0.44);
  }
  68% {
    transform: scale(1.12, 1.15);
  }
  86% {
    transform: scale(0.8, 0.38);
  }
  100% {
    transform: scale(0.76, 0.34);
  }
}

/* 头像名称与状态 */
.ai-avatar-section h3 {
  margin: 12px 0 4px;
  font-size: 19px;
  color: #0f172a;
  font-weight: 600;
}

.avatar-description {
  margin: 0;
  color: #64748b;
  font-size: 13px;
}

/* AI 语音控制胶囊栏 */
.ai-voice-panel {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  margin-top: 20px;
  padding: 7px 10px 7px 18px;
  border-radius: 999px;
  background: rgba(248, 250, 252, 0.9);
  border: 1px solid rgba(226, 232, 240, 0.85);
  box-shadow: 0 4px 12px rgba(15, 23, 42, 0.03);
  transition: border-color 0.3s ease, box-shadow 0.3s ease;
  flex-wrap: wrap;
}

.ai-voice-panel.speaking {
  border-color: rgba(56, 189, 248, 0.45);
  box-shadow: 0 4px 16px rgba(56, 189, 248, 0.12);
}

.voice-status {
  color: #475569;
  font-size: 13px;
  font-weight: 500;
}

/* 语音波形 */
.voice-wave {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 22px;
  gap: 3.5px;
}

.voice-wave span {
  width: 3.5px;
  height: 6px;
  border-radius: 5px;
  background: linear-gradient(180deg, #38bdf8, #35e9ff);
}

.voice-wave.active span {
  animation: voice-wave-animation 0.68s ease-in-out infinite alternate;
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
    height: 5px;
  }
  to {
    height: 20px;
  }
}

/* ==========================================
   六、渐隐高光分割线
========================================== */

.section-divider {
  height: 1px;
  width: 100%;
  background: linear-gradient(
    90deg,
    rgba(226, 232, 240, 0) 0%,
    rgba(148, 163, 184, 0.28) 50%,
    rgba(226, 232, 240, 0) 100%
  );
}

/* ==========================================
   七、下半区：候选人回答区域
========================================== */

.answer-section {
  padding: 26px 32px 30px;
  background: rgba(255, 255, 255, 0.55);
}

.answer-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.answer-header h3 {
  margin: 0 0 4px;
  font-size: 16px;
  font-weight: 600;
  color: #0f172a;
}

.answer-header p {
  margin: 0;
  font-size: 13px;
  color: #64748b;
}

/* ASR 状态胶囊 */
.asr-status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 5px 12px;
  border-radius: 999px;
  background: rgba(241, 245, 249, 0.85);
  border: 1px solid rgba(226, 232, 240, 0.8);
  font-size: 12px;
  color: #64748b;
  transition: all 0.25s ease;
}

.asr-status.active {
  background: rgba(254, 242, 242, 0.9);
  border-color: rgba(252, 165, 165, 0.6);
  color: #dc2626;
}

.asr-status span {
  display: flex;
  align-items: center;
  gap: 5px;
}

/* 输入框外壳与焦点/录音态微光 */
.textarea-shell {
  border-radius: 14px;
  transition: box-shadow 0.25s ease;
}

.textarea-shell.is-recording {
  box-shadow: 0 0 0 3px rgba(248, 113, 113, 0.18);
}

.textarea-shell.is-transcribing {
  box-shadow: 0 0 0 3px rgba(251, 191, 36, 0.2);
}

:deep(.el-textarea__inner) {
  border-radius: 14px;
  padding: 14px 16px;
  font-size: 14px;
  line-height: 1.75;
  color: #1e293b;
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid #e2e8f0;
  box-shadow: inset 0 1px 2px rgba(15, 23, 42, 0.02);
  transition: border-color 0.2s ease, box-shadow 0.2s ease, background 0.2s ease;
}

:deep(.el-textarea__inner:focus) {
  background: #ffffff;
  border-color: #38bdf8;
  box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.14);
}

/* 输入操作栏 */
.input-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-top: 16px;
}

.input-tools {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.mic-btn.recording {
  animation: mic-pulse 1.5s ease-in-out infinite;
}

@keyframes mic-pulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.28);
  }
  50% {
    box-shadow: 0 0 0 6px rgba(239, 68, 68, 0);
  }
}

.input-tip {
  font-size: 12px;
  color: #94a3b8;
}

.submit-btn {
  padding-left: 24px;
  padding-right: 24px;
  font-weight: 500;
  background: linear-gradient(135deg, #2563eb 0%, #0ea5e9 100%);
  border: none;
  box-shadow: 0 6px 16px rgba(14, 165, 233, 0.24);
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 8px 20px rgba(14, 165, 233, 0.32);
}

.submit-btn:disabled {
  background: #cbd5e1;
  box-shadow: none;
}

/* ==========================================
   八、面试结束区域
========================================== */

.finished-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 24px 56px;
  background: rgba(255, 255, 255, 0.55);
}

.finished-icon-wrap {
  width: 76px;
  height: 76px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: radial-gradient(circle, rgba(34, 197, 94, 0.16) 0%, rgba(34, 197, 94, 0.04) 70%);
}

.finished-icon {
  font-size: 52px;
  color: #22c55e;
}

.finished-section h3 {
  margin: 18px 0 8px;
  font-size: 20px;
  color: #0f172a;
}

.finished-section p {
  color: #64748b;
  font-size: 14px;
  margin: 0 0 24px;
}

/* ==========================================
   九、移动端与中等屏幕适配
========================================== */

@media (max-width: 1360px) {
  .camera-monitor {
    width: 196px;
    right: 16px;
  }
}

@media (max-width: 768px) {
  .camera-monitor {
    top: 76px;
    right: 12px;
    width: 156px;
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

  .avatar-stage {
    width: 220px;
    height: 220px;
  }

  .avatar-wrapper {
    width: 206px;
    height: 206px;
  }

  .ai-voice-panel {
    gap: 10px;
    padding: 8px 14px;
  }

  .answer-section {
    padding: 20px 16px 24px;
  }

  .input-footer {
    align-items: stretch;
    flex-direction: column;
  }

  .submit-btn {
    width: 100%;
  }
}
</style>