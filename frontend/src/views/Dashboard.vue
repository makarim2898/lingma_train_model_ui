<template>
  <div class="dashboard-container">
    <CContainer fluid>
      <CRow class="mb-4">
        <CCol>
          <h1 class="text-gradient mb-2">YOLO Training Studio</h1>
          <p class="text-medium-emphasis">Train YOLO models with real-time monitoring and automated analysis</p>
        </CCol>
      </CRow>

      <!-- Stats Cards -->
      <CRow class="g-4 mb-4">
        <CCol md="3">
          <CCard class="stats-card">
            <CCardBody>
              <div class="d-flex align-items-center">
                <div class="stat-icon rounded-3 p-3 me-3" style="background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);">
                  <CIcon :icon="cilSpeedometer" size="xl" style="color: white;" />
                </div>
                <div>
                  <div class="text-medium-emphasis small">Active Training</div>
                  <div class="fs-4 fw-bold">{{ trainingStore.isTrainingActive ? 'Yes' : 'No' }}</div>
                </div>
              </div>
            </CCardBody>
          </CCard>
        </CCol>

        <CCol md="3">
          <CCard class="stats-card">
            <CCardBody>
              <div class="d-flex align-items-center">
                <div class="stat-icon rounded-3 p-3 me-3" style="background: linear-gradient(135deg, #10b981 0%, #34d399 100%);">
                  <CIcon :icon="cilCheckCircle" size="xl" style="color: white;" />
                </div>
                <div>
                  <div class="text-medium-emphasis small">Completed Runs</div>
                  <div class="fs-4 fw-bold">{{ completedRunsCount }}</div>
                </div>
              </div>
            </CCardBody>
          </CCard>
        </CCol>

        <CCol md="3">
          <CCard class="stats-card">
            <CCardBody>
              <div class="d-flex align-items-center">
                <div class="stat-icon rounded-3 p-3 me-3" style="background: linear-gradient(135deg, #06b6d1 0%, #22d3ee 100%);">
                  <CIcon :icon="cilChartLine" size="xl" style="color: white;" />
                </div>
                <div>
                  <div class="text-medium-emphasis small">Avg mAP50</div>
                  <div class="fs-4 fw-bold">{{ averageMap50 }}</div>
                </div>
              </div>
            </CCardBody>
          </CCard>
        </CCol>

        <CCol md="3">
          <CCard class="stats-card">
            <CCardBody>
              <div class="d-flex align-items-center">
                <div class="stat-icon rounded-3 p-3 me-3" style="background: linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%);">
                  <CIcon :icon="cilClock" size="xl" style="color: white;" />
                </div>
                <div>
                  <div class="text-medium-emphasis small">Total Training Time</div>
                  <div class="fs-4 fw-bold">{{ totalTrainingTime }}</div>
                </div>
              </div>
            </CCardBody>
          </CCard>
        </CCol>
      </CRow>

      <!-- Quick Actions -->
      <CRow class="g-4 mb-4">
        <CCol lg="6">
          <CCard class="action-card h-100">
            <CCardHeader class="border-bottom">
              <div class="d-flex align-items-center">
                <CIcon :icon="cilLightbulb" size="lg" class="me-2" style="color: #6366f1;" />
                <span class="fw-semibold">Quick Start</span>
              </div>
            </CCardHeader>
            <CCardBody>
              <p class="text-medium-emphasis mb-4">Start training a new YOLO model in minutes</p>
              <router-link to="/new-training" class="btn btn-primary w-100">
                <CIcon :icon="cilPlus" class="me-2" />
                New Training Run
              </router-link>
            </CCardBody>
          </CCard>
        </CCol>

        <CCol lg="6">
          <CCard class="action-card h-100">
            <CCardHeader class="border-bottom">
              <div class="d-flex align-items-center">
                <CIcon :icon="cilHistory" size="lg" class="me-2" style="color: #10b981;" />
                <span class="fw-semibold">Recent Activity</span>
              </div>
            </CCardHeader>
            <CCardBody>
              <div v-if="recentRuns.length > 0">
                <div v-for="run in recentRuns" :key="run.id" class="d-flex justify-content-between align-items-center mb-3 pb-3 border-bottom" style="border-color: rgba(0,0,0,0.08) !important;">
                  <div>
                    <div class="fw-semibold">{{ run.run_name }}</div>
                    <div class="small text-medium-emphasis">{{ run.model_type }} • {{ formatDate(run.created_at) }}</div>
                  </div>
                  <CBadge :color="getStatusColor(run.status)">{{ run.status }}</CBadge>
                </div>
                <router-link to="/history" class="btn btn-outline-primary w-100">View All History</router-link>
              </div>
              <div v-else class="text-center py-4">
                <CIcon :icon="cilInbox" size="3xl" class="text-medium-emphasis mb-3" />
                <p class="text-medium-emphasis">No training runs yet</p>
              </div>
            </CCardBody>
          </CCard>
        </CCol>
      </CRow>

      <!-- Active Training Alert -->
      <CAlert v-if="trainingStore.isTrainingActive" color="primary" class="mt-4">
        <div class="d-flex align-items-center">
          <CIcon :icon="cilReload" size="lg" class="me-3 animate-spin" />
          <div class="flex-grow-1">
            <strong>Training in Progress</strong>
            <p class="mb-0 small">Run #{{ trainingStore.currentRunId }} - {{ trainingStore.trainingStatus }}</p>
          </div>
          <router-link :to="`/monitor/${trainingStore.currentRunId}`" class="btn btn-sm btn-light">
            Monitor Live
          </router-link>
        </div>
      </CAlert>
    </CContainer>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { CIcon } from '@coreui/icons-vue'
import { cilSpeedometer, cilCheckCircle, cilChartLine, cilClock, cilLightbulb, cilPlus, cilHistory, cilReload, cilInbox } from '@coreui/icons'
import { useTrainingStore } from '../stores/trainingStore'

const trainingStore = useTrainingStore()

const completedRunsCount = computed(() => {
  return trainingStore.runHistory.filter((r: any) => r.status === 'completed').length
})

const averageMap50 = computed(() => {
  const completed = trainingStore.runHistory.filter((r: any) => r.status === 'completed' && r.final_map50)
  if (completed.length === 0) return 'N/A'
  const avg = completed.reduce((sum: number, r: any) => sum + parseFloat(r.final_map50), 0) / completed.length
  return avg.toFixed(3)
})

const totalTrainingTime = computed(() => {
  const total = trainingStore.runHistory.reduce((sum: number, r: any) => {
    return sum + (parseInt(r.training_time_seconds) || 0)
  }, 0)
  
  if (total === 0) return '0h'
  
  const hours = Math.floor(total / 3600)
  const minutes = Math.floor((total % 3600) / 60)
  
  if (hours > 0) return `${hours}h ${minutes}m`
  return `${minutes}m`
})

const recentRuns = computed(() => {
  return trainingStore.runHistory.slice(0, 5)
})

const getStatusColor = (status: string) => {
  switch (status) {
    case 'completed': return 'success'
    case 'running': return 'primary'
    case 'failed': return 'danger'
    case 'pending': return 'warning'
    default: return 'secondary'
  }
}

const formatDate = (dateString: string) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

onMounted(async () => {
  await trainingStore.initialize()
})
</script>

<style scoped>
.dashboard-container {
  padding: 2rem 0;
  background: linear-gradient(135deg, #f5f7fa 0%, #e8eaf6 100%);
  min-height: 100vh;
}

.stats-card {
  transition: transform 0.2s, box-shadow 0.2s;
  border: none;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
  background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
}

.stats-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 16px rgba(99, 102, 241, 0.15);
}

.stat-icon {
  min-width: 60px;
  text-align: center;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
  box-shadow: 0 4px 8px rgba(99, 102, 241, 0.2);
}

.action-card {
  transition: all 0.3s;
  border: none;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
  background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
}

.action-card:hover {
  box-shadow: 0 12px 28px rgba(99, 102, 241, 0.2);
  transform: translateY(-2px);
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.animate-spin {
  animation: spin 2s linear infinite;
}

.text-gradient {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.btn-primary {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border: none;
  box-shadow: 0 4px 8px rgba(99, 102, 241, 0.2);
}

.btn-primary:hover {
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
  box-shadow: 0 6px 12px rgba(99, 102, 241, 0.3);
}

.btn-outline-primary {
  color: #6366f1;
  border-color: #6366f1;
}

.btn-outline-primary:hover {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border-color: #6366f1;
  color: white;
}

.stats-card .text-primary {
  color: #ffffff !important;
  filter: brightness(1.1);
}

.stats-card .text-success {
  color: #ffffff !important;
}

.stats-card .text-info {
  color: #ffffff !important;
}

.stats-card .text-warning {
  color: #ffffff !important;
}
</style>