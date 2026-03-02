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
                <div class="stat-icon bg-primary bg-opacity-10 rounded-3 p-3 me-3">
                  <CIcon :icon="cilSpeedometer" size="xl" class="text-primary" />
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
                <div class="stat-icon bg-success bg-opacity-10 rounded-3 p-3 me-3">
                  <CIcon :icon="cilCheckCircle" size="xl" class="text-success" />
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
                <div class="stat-icon bg-info bg-opacity-10 rounded-3 p-3 me-3">
                  <CIcon :icon="cilChartLine" size="xl" class="text-info" />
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
                <div class="stat-icon bg-warning bg-opacity-10 rounded-3 p-3 me-3">
                  <CIcon :icon="cilClock" size="xl" class="text-warning" />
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
            <CCardHeader class="border-bottom border-secondary border-opacity-25">
              <div class="d-flex align-items-center">
                <CIcon :icon="cilLightbulb" size="lg" class="me-2 text-primary" />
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
            <CCardHeader class="border-bottom border-secondary border-opacity-25">
              <div class="d-flex align-items-center">
                <CIcon :icon="cilHistory" size="lg" class="me-2 text-success" />
                <span class="fw-semibold">Recent Activity</span>
              </div>
            </CCardHeader>
            <CCardBody>
              <div v-if="recentRuns.length > 0">
                <div v-for="run in recentRuns" :key="run.id" class="d-flex justify-content-between align-items-center mb-3 pb-3 border-bottom border-secondary border-opacity-25">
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
}

.stats-card {
  transition: transform 0.2s;
}

.stats-card:hover {
  transform: translateY(-2px);
}

.stat-icon {
  min-width: 60px;
  text-align: center;
}

.action-card {
  transition: all 0.3s;
}

.action-card:hover {
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.15);
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.animate-spin {
  animation: spin 2s linear infinite;
}
</style>