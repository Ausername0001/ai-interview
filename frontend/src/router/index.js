import InterviewDetail from '../views/admin/InterviewDetail.vue'
import { createRouter, createWebHistory } from 'vue-router'

import Resume from '../views/Resume.vue'
import Interview from '../views/Interview.vue'
import Dashboard from '../views/Dashboard.vue'
import Report from '../views/Report.vue'

import AdminLayout from '../layouts/AdminLayout.vue'
import ResumeManagement from '../views/admin/ResumeManagement.vue'
import InterviewHistory from '../views/admin/InterviewHistory.vue'

const routes = [
  // 候选人端
  {
    path: '/',
    name: 'CandidateResume',
    component: Resume
  },
  {
    path: '/interview/:sessionId',
    name: 'CandidateInterview',
    component: Interview
  },

  // 面试官端
  {
    path: '/admin',
    component: AdminLayout,
    children: [
      {
        path: '',
        redirect: '/admin/dashboard'
      },
      {
        path: 'dashboard',
        name: 'AdminDashboard',
        component: Dashboard
      },
      {
        path: 'resumes',
        name: 'AdminResumes',
        component: ResumeManagement
      },
      {
        path: 'interviews',
        name: 'AdminInterviews',
        component: InterviewHistory
      },
      {
        path: 'interviews/:sessionId',
        name: 'AdminInterviewDetail',
        component: InterviewDetail
      },
      {
        path: 'reports/:sessionId',
        name: 'AdminReport',
        component: Report
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
