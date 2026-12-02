
<template>
  <div class="report-page">
    <div class="page-header">
      <div>
        <h2>面试评估报告</h2>
        <p>AI生成的候选人初步面试评估，仅供招聘人员参考。</p>
      </div>

      <el-button @click="loadReport" :loading="loading">
        刷新报告
      </el-button>
    </div>

    <div v-if="loading" class="loading">
      <el-skeleton :rows="8" animated />
    </div>

    <el-empty
      v-else-if="error"
      description="暂时无法获取面试报告"
    >
      <el-button type="primary" @click="loadReport">
        重新加载
      </el-button>
    </el-empty>

    <template v-else-if="report">

      <!-- 候选人基本信息 -->
      <el-card class="report-card">
        <template #header>
          <span class="card-title">一、候选人基本信息</span>
        </template>

        <el-descriptions :column="2" border>
          <el-descriptions-item label="姓名">
            {{ report.candidate_info.name }}
          </el-descriptions-item>

          <el-descriptions-item label="应聘公司">
            {{ report.candidate_info.company }}
          </el-descriptions-item>

          <el-descriptions-item label="应聘岗位">
            {{ report.candidate_info.position }}
          </el-descriptions-item>

          <el-descriptions-item label="学校及学历">
            {{ report.candidate_info.school_degree }}
          </el-descriptions-item>

          <el-descriptions-item label="专业">
            {{ report.candidate_info.major }}
          </el-descriptions-item>

          <el-descriptions-item label="毕业时间">
            {{ report.candidate_info.graduation_time }}
          </el-descriptions-item>

          <el-descriptions-item label="主要技术栈" :span="2">
            <el-tag
              v-for="(item, index) in report.candidate_info.tech_stack"
              :key="index"
              class="tag-item"
            >
              {{ item }}
            </el-tag>
            <span v-if="!report.candidate_info.tech_stack?.length">
              未提及
            </span>
          </el-descriptions-item>

          <el-descriptions-item label="相关项目" :span="2">
            <div
              v-for="(item, index) in report.candidate_info.projects"
              :key="index"
            >
              {{ item }}
            </div>
            <span v-if="!report.candidate_info.projects?.length">
              未提及
            </span>
          </el-descriptions-item>
        </el-descriptions>
      </el-card>

      <!-- 面试概况 -->
      <el-card class="report-card">
        <template #header>
          <span class="card-title">二、面试概况</span>
        </template>

        <el-descriptions :column="2" border>
          <el-descriptions-item label="面试回答轮数">
            {{ report.interview_overview.total_turns }}
          </el-descriptions-item>

          <el-descriptions-item label="面试状态">
            <el-tag type="success" v-if="report.interview_overview.completed">
              已完成
            </el-tag>
            <el-tag type="warning" v-else>
              未完成
            </el-tag>
          </el-descriptions-item>

          <el-descriptions-item label="整体情况" :span="2">
            {{ report.interview_overview.summary }}
          </el-descriptions-item>
        </el-descriptions>
      </el-card>

      <!-- 面试内容摘要 -->
      <el-card class="report-card">
        <template #header>
          <span class="card-title">三、面试内容摘要</span>
        </template>

        <div
          v-for="(label, key) in contentLabels"
          :key="key"
          class="summary-item"
        >
          <div class="summary-label">{{ label }}</div>
          <div class="summary-content">
            {{ report.content_summary[key] || '未提及' }}
          </div>
        </div>
      </el-card>

      <!-- 能力评分 -->
      <el-card class="report-card">
        <template #header>
          <span class="card-title">四、AI初步评分</span>
        </template>

        <div
          v-for="(item, index) in report.scores.dimensions"
          :key="index"
          class="score-item"
        >
          <div class="score-header">
            <span>{{ item.name }}</span>

            <el-tag
              v-if="typeof item.score === 'number'"
              type="primary"
            >
              {{ item.score }} / 10
            </el-tag>

            <el-tag v-else type="info">
              {{ item.score }}
            </el-tag>
          </div>

          <el-progress
            v-if="typeof item.score === 'number'"
            :percentage="item.score * 10"
            :stroke-width="10"
            :show-text="false"
          />

          <div class="evidence">
            评分依据：{{ item.evidence }}
          </div>
        </div>

        <el-divider />

        <div class="overall-score">
          <div>
            <div class="overall-label">综合参考分</div>
            <div class="evidence">
              {{ report.scores.overall_evidence }}
            </div>
          </div>

          <div class="overall-number">
            {{ report.scores.overall_reference_score }}
            <span v-if="typeof report.scores.overall_reference_score === 'number'">
              / 10
            </span>
          </div>
        </div>
      </el-card>

      <!-- 候选人优势 -->
      <el-card class="report-card">
        <template #header>
          <span class="card-title">五、候选人优势</span>
        </template>

        <ul class="report-list">
          <li v-for="(item, index) in report.strengths" :key="index">
            {{ item }}
          </li>
        </ul>
      </el-card>

      <!-- 待提升点 -->
      <el-card class="report-card">
        <template #header>
          <span class="card-title">六、待提升点</span>
        </template>

        <div
          v-for="(item, index) in report.improvements"
          :key="index"
          class="improvement-item"
        >
          <el-tag type="warning">{{ item.category }}</el-tag>
          <p>{{ item.description }}</p>
          <div class="evidence">
            事实依据：{{ item.evidence }}
          </div>
        </div>
      </el-card>

      <!-- 岗位匹配分析 -->
      <el-card class="report-card">
        <template #header>
          <span class="card-title">七、岗位匹配分析</span>
        </template>

        <div
          v-for="(item, index) in report.job_match"
          :key="index"
          class="match-item"
        >
          <h4>{{ item.dimension }}</h4>
          <p>{{ item.analysis }}</p>
          <div class="evidence">
            分析依据：{{ item.evidence }}
          </div>
        </div>
      </el-card>

      <!-- 初步建议 -->
      <el-card class="report-card">
        <template #header>
          <span class="card-title">八、AI初步建议</span>
        </template>

        <div class="recommendation">
          <el-tag
            size="large"
            :type="recommendationType"
          >
            {{ report.recommendation.decision }}
          </el-tag>

          <ul class="report-list">
            <li
              v-for="(item, index) in report.recommendation.reasons"
              :key="index"
            >
              {{ item }}
            </li>
          </ul>
        </div>

        <p class="disclaimer">
          {{ report.recommendation.disclaimer }}
        </p>
      </el-card>

      <!-- 人工复核 -->
      <el-card class="report-card">
        <template #header>
          <span class="card-title">九、建议人工复核的问题</span>
        </template>

        <ul class="report-list">
          <li
            v-for="(item, index) in report.manual_review"
            :key="index"
          >
            {{ item }}
          </li>
        </ul>
      </el-card>

    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const route = useRoute()

const report = ref(null)
const loading = ref(false)
const error = ref(false)

const contentLabels = {
  self_introduction: '自我介绍与求职动机',
  programming_basics: '编程语言及计算机基础',
  project_experience: '项目经历与个人贡献',
  technical_understanding: '岗位相关技术理解',
  problem_solving: '场景分析与问题解决',
  communication_learning: '沟通协作与学习能力',
  internship_arrangement: '实习时间及到岗安排'
}

const recommendationType = computed(() => {
  const decision = report.value?.recommendation?.decision

  if (decision === '推荐复试') {
    return 'success'
  }

  if (decision === '暂不推荐') {
    return 'danger'
  }

  return 'warning'
})

async function loadReport() {

  const sessionId = route.params.sessionId

  if (!sessionId) {
    error.value = true
    ElMessage.error('缺少面试会话ID')
    return
  }

  loading.value = true
  error.value = false

  try {

    const response = await axios.get(
      `/api/session/${sessionId}/summary`
    )

    let data = response.data

    // 兼容后端返回字符串或对象
    let summary = data.summary ?? data

    if (typeof summary === 'string') {
      summary = JSON.parse(summary)
    }

    if (!summary.candidate_info || !summary.scores) {
      throw new Error('报告数据结构不完整')
    }

    report.value = summary

  } catch (err) {

    console.error('获取面试报告失败:', err)

    error.value = true

    ElMessage.error(
      err.response?.data?.detail || '获取面试报告失败'
    )

  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadReport()
})
</script>

<style scoped>
.report-page {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;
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
}

.page-header p {
  color: #909399;
  margin: 0;
}

.report-card {
  margin-bottom: 20px;
  border-radius: 10px;
}

.card-title {
  font-size: 17px;
  font-weight: 600;
}

.tag-item {
  margin-right: 8px;
  margin-bottom: 5px;
}

.summary-item,
.match-item,
.improvement-item {
  padding: 14px 0;
  border-bottom: 1px solid #ebeef5;
}

.summary-item:last-child,
.match-item:last-child,
.improvement-item:last-child {
  border-bottom: none;
}

.summary-label {
  font-weight: 600;
  margin-bottom: 8px;
}

.summary-content {
  color: #606266;
  line-height: 1.8;
  white-space: pre-wrap;
}

.score-item {
  margin-bottom: 24px;
}

.score-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  font-weight: 500;
}

.evidence {
  color: #909399;
  font-size: 13px;
  line-height: 1.7;
  margin-top: 9px;
}

.overall-score {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.overall-label {
  font-weight: 600;
  font-size: 16px;
}

.overall-number {
  font-size: 28px;
  font-weight: 700;
  color: #409eff;
}

.report-list {
  padding-left: 22px;
  line-height: 2;
  color: #606266;
}

.improvement-item p,
.match-item p {
  line-height: 1.8;
  color: #606266;
}

.match-item h4 {
  margin: 0 0 8px;
}

.recommendation {
  padding: 8px 0;
}

.disclaimer {
  color: #909399;
  font-size: 13px;
  margin-top: 18px;
}

.loading {
  padding: 30px;
}
</style>
