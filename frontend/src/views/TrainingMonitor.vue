<template>
  <CContainer fluid>
    <!-- Header -->
    <CRow class="mb-4">
      <CCol>
        <div class="d-flex justify-content-between align-items-center">
          <div>
            <h2 class="text-gradient mb-1">
              <CIcon :icon="cilPlus" class="me-2" />
              Training Monitor
            </h2>
            <p class="text-medium-emphasis mb-0">
              Run #{{ runId }} • {{ trainingStore.trainingStatus }}
            </p>
          </div>
          
          <div class="d-flex gap-2">
            <CBadge :color="connectionColor" class="px-3 py-2">
              <span class="dot me-2"></span>
              {{ trainingStore.connectionStatus }}
            </CBadge>
          </div>
        </div>
      </CCol>
    </CRow>

    <!-- Loading State -->
    <div v-if="isLoading" class="text-center py-5">
      <CSpinner color="primary" size="lg" class="mb-3" />
      <p class="text-medium-emphasis">Loading training data...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="text-center py-5">
      <CIcon :icon="cilXCircle" size="3xl" class="text-danger mb-3" />
      <h4>Error loading training data</h4>
      <p class="text-medium-emphasis">{{ error }}</p>
      <CButton color="primary" @click="loadData">Retry</CButton>
    </div>

    <!-- Training Content -->
    <div v-else>
      <!-- Status Alert -->
      <CAlert :color="statusAlertColor" class="mb-4">
        <div class="d-flex align-items-center">
          <CIcon :icon="statusIcon" size="lg" class="me-3" />
          <div class="flex-grow-1">
            <strong>{{ statusTitle }}</strong>
            <p class="mb-0 small">{{ statusMessage }}</p>
          </div>
        </div>
      </CAlert>

      <!-- Progress Section -->
      <CRow class="g-4 mb-4">
        <CCol lg="8">
          <CCard>
            <CCardHeader class="border-bottom">
              <h6 class="mb-0">
                <CIcon :icon="cilSpeedometer" class="me-2" style="color: #6366f1;" />
                Training Progress
              </h6>
            </CCardHeader>
            <CCardBody>
              <div class="mb-3">
                <div class="d-flex justify-content-between mb-2">
                  <span class="text-medium-emphasis">Epoch {{ currentEpoch }} / {{ totalEpochs }}</span>
                  <span class="fw-semibold">{{ progressPercent }}%</span>
                </div>
                <CProgress thin :value="progressPercent" color="primary" animated />
              </div>

              <!-- Metrics Grid -->
              <CRow class="g-3 mt-3">
                <CCol md="3">
                  <div class="metric-box bg-primary bg-opacity-10 rounded-3 p-3 text-center">
                    <div class="text-medium-emphasis small mb-1">Train Loss</div>
                    <div class="fs-4 fw-bold text-primary">{{ formatMetric(latestMetrics?.train_loss) }}</div>
                  </div>
                </CCol>
                
                <CCol md="3">
                  <div class="metric-box bg-success bg-opacity-10 rounded-3 p-3 text-center">
                    <div class="text-medium-emphasis small mb-1">mAP50</div>
                    <div class="fs-4 fw-bold text-success">{{ formatMetric(latestMetrics?.map50) }}</div>
                  </div>
                </CCol>
                
                <CCol md="3">
                  <div class="metric-box bg-info bg-opacity-10 rounded-3 p-3 text-center">
                    <div class="text-medium-emphasis small mb-1">mAP50-95</div>
                    <div class="fs-4 fw-bold text-info">{{ formatMetric(latestMetrics?.map50_95) }}</div>
                  </div>
                </CCol>
                
                <CCol md="3">
                  <div class="metric-box bg-warning bg-opacity-10 rounded-3 p-3 text-center">
                    <div class="text-medium-emphasis small mb-1">Precision</div>
                    <div class="fs-4 fw-bold text-warning">{{ formatMetric(latestMetrics?.precision) }}</div>
                  </div>
                </CCol>
              </CRow>
            </CCardBody>
          </CCard>
        </CCol>

        <CCol lg="4">
          <CCard>
            <CCardHeader class="border-bottom">
              <h6 class="mb-0">
                <CIcon :icon="cilInfo" class="me-2" style="color: #06b6d1;" />
                Run Info
              </h6>
            </CCardHeader>
            <CCardBody>
              <div class="mb-3">
                <div class="text-medium-emphasis small">Model</div>
                <div class="fw-semibold">{{ runInfo?.model_type || '-' }}</div>
              </div>

              <div class="mb-3">
                <div class="text-medium-emphasis small">Project</div>
                <div class="fw-semibold">{{ runInfo?.project_name || '-' }}</div>
              </div>

              <div class="mb-3">
                <div class="text-medium-emphasis small">Run Name</div>
                <div class="fw-semibold">{{ runInfo?.run_name || '-' }}</div>
              </div>

              <div class="mb-3">
                <div class="text-medium-emphasis small">Image Size</div>
                <div class="fw-semibold">{{ runInfo?.image_size || '-' }} px</div>
              </div>

              <div class="mb-3">
                <div class="text-medium-emphasis small">Started At</div>
                <div class="fw-semibold">{{ formatDate(runInfo?.created_at) }}</div>
              </div>

              <div v-if="trainingStore.finalMetrics" class="mt-4 pt-3 border-top border-secondary border-opacity-25">
                <h6 class="fw-semibold mb-3">Final Results</h6>
                <div class="mb-2 d-flex justify-content-between">
                  <span class="text-medium-emphasis small">Final mAP50</span>
                  <span class="fw-semibold">{{ formatMetric(trainingStore.finalMetrics.map50) }}</span>
                </div>
                <div class="mb-2 d-flex justify-content-between">
                  <span class="text-medium-emphasis small">Best Epoch</span>
                  <span class="fw-semibold">{{ trainingStore.finalMetrics.best_epoch }}</span>
                </div>
              </div>
            </CCardBody>
          </CCard>
        </CCol>
      </CRow>

      <!-- Charts -->
      <CRow class="g-4 mb-4">
        <CCol lg="6">
          <CCard>
            <CCardHeader class="border-bottom">
              <h6 class="mb-0">
                <CIcon :icon="cilChartLine" class="me-2" style="color: #10b981;" />
                Loss Curves
              </h6>
            </CCardHeader>
            <CCardBody>
              <LineChart 
                v-if="lossChartData.labels.length > 0"
                :data="lossChartData"
                :options="chartOptions"
              />
              <div v-else class="text-center py-5 text-medium-emphasis">
                No data yet. Waiting for epoch updates...
              </div>
            </CCardBody>
          </CCard>
        </CCol>

        <CCol lg="6">
          <CCard>
            <CCardHeader class="border-bottom">
              <h6 class="mb-0">
                <CIcon :icon="cilTag" class="me-2" style="color: #6366f1;" />
                mAP Progress
              </h6>
            </CCardHeader>
            <CCardBody>
              <LineChart 
                v-if="mapChartData.labels.length > 0"
                :data="mapChartData"
                :options="chartOptions"
              />
              <div v-else class="text-center py-5 text-medium-emphasis">
                No data yet. Waiting for epoch updates...
              </div>
            </CCardBody>
          </CCard>
        </CCol>
      </CRow>

      <!-- Metrics Table -->
      <CRow class="mb-4">
        <CCol>
          <CCard>
            <CCardHeader class="border-bottom">
              <h6 class="mb-0">
                <CIcon :icon="cilList" class="me-2" style="color: #f59e0b;" />
                Epoch History
              </h6>
            </CCardHeader>
            <CCardBody>
              <CTable hover responsive small>
                <CTableHead color="dark">
                  <CTableRow>
                    <CTableHeaderCell>Epoch</CTableHeaderCell>
                    <CTableHeaderCell>Train Loss</CTableHeaderCell>
                    <CTableHeaderCell>Val Loss</CTableHeaderCell>
                    <CTableHeaderCell>mAP50</CTableHeaderCell>
                    <CTableHeaderCell>mAP50-95</CTableHeaderCell>
                    <CTableHeaderCell>Precision</CTableHeaderCell>
                    <CTableHeaderCell>Recall</CTableHeaderCell>
                  </CTableRow>
                </CTableHead>
                <CTableBody>
                  <CTableRow v-for="metric in reversedMetrics" :key="metric.epoch">
                    <CTableDataCell><CBadge color="info">{{ metric.epoch }}</CBadge></CTableDataCell>
                    <CTableDataCell>{{ formatMetric(metric.train_loss) }}</CTableDataCell>
                    <CTableDataCell>{{ formatMetric(metric.val_loss) }}</CTableDataCell>
                    <CTableDataCell>{{ formatMetric(metric.map50) }}</CTableDataCell>
                    <CTableDataCell>{{ formatMetric(metric.map50_95) }}</CTableDataCell>
                    <CTableDataCell>{{ formatMetric(metric.precision) }}</CTableDataCell>
                    <CTableDataCell>{{ formatMetric(metric.recall) }}</CTableDataCell>
                  </CTableRow>
                  <CTableRow v-if="trainingStore.epochMetrics.length === 0">
                    <CTableDataCell colspan="7" class="text-center text-medium-emphasis">
                      No epochs completed yet
                    </CTableDataCell>
                  </CTableRow>
                </CTableBody>
              </CTable>
            </CCardBody>
          </CCard>
        </CCol>
      </CRow>

      <!-- Completion Actions -->
      <div v-if="trainingStore.trainingStatus === 'completed'" class="mt-4">
        <CAlert color="success">
          <div class="d-flex justify-content-between align-items-center">
            <div>
              <CIcon :icon="cilCheckCircle" class="me-2" />
              <strong>Training Completed Successfully!</strong>
              <p class="mb-0 small">Your model is ready for download and deployment.</p>
            </div>
            <div class="d-flex gap-2">
              <CButton color="light" @click="downloadArtifacts">
                <CIcon :icon="cilCloudDownload" class="me-2" />
                Download Artifacts
              </CButton>
              <router-link :to="`/runs/${runId}`" class="btn btn-primary">
                View Detailed Results
              </router-link>
            </div>
          </div>
        </CAlert>
      </div>
    </div>
  </CContainer>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { CIcon } from '@coreui/icons-vue'
import { cilPlus, cilSpeedometer, cilInfo, cilChartLine, cilTag, cilList, cilCheckCircle, cilCloudDownload, cilReload, cilXCircle } from '@coreui/icons'
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from 'chart.js'
import { useTrainingStore } from '../stores/trainingStore'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend)

const route = useRoute()
const trainingStore = useTrainingStore()

const runId = computed(() => Number(route.params.runId))
const isLoading = ref(true)
const error = ref('')
const runInfo = ref<any>(null)

const currentEpoch = computed(() => trainingStore.latestMetrics?.epoch || 0)
const totalEpochs = computed(() => trainingStore.finalMetrics?.total_epochs || 100)
const progressPercent = computed(() => {
  if (!trainingStore.latestMetrics) return 0
  return Math.round((currentEpoch.value / totalEpochs.value) * 100)
})

const latestMetrics = computed(() => trainingStore.latestMetrics)

const reversedMetrics = computed(() => {
  return [...trainingStore.epochMetrics].reverse()
})

const lossChartData = computed(() => {
  return {
    labels: trainingStore.epochMetrics.map(m => `Epoch ${m.epoch}`),
    datasets: [
      {
        label: 'Train Loss',
        data: trainingStore.epochMetrics.map(m => m.train_loss),
        borderColor: 'rgb(99, 102, 241)',
        backgroundColor: 'rgba(99, 102, 241, 0.1)',
        tension: 0.4
      },
      {
        label: 'Validation Loss',
        data: trainingStore.epochMetrics.map(m => m.val_loss),
        borderColor: 'rgb(168, 85, 247)',
        backgroundColor: 'rgba(168, 85, 247, 0.1)',
        tension: 0.4
      }
    ]
  }
})

const mapChartData = computed(() => {
  return {
    labels: trainingStore.epochMetrics.map(m => `Epoch ${m.epoch}`),
    datasets: [
      {
        label: 'mAP50',
        data: trainingStore.epochMetrics.map(m => m.map50),
        borderColor: 'rgb(34, 197, 94)',
        backgroundColor: 'rgba(34, 197, 94, 0.1)',
        tension: 0.4
      },
      {
        label: 'mAP50-95',
        data: trainingStore.epochMetrics.map(m => m.map50_95),
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        tension: 0.4
      }
    ]
  }
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: true,
  plugins: {
    legend: {
      position: 'top' as const,
      labels: {
        color: '#e4e6ef'
      }
    }
  },
  scales: {
    x: {
      ticks: { color: '#9ca3af' },
      grid: { color: 'rgba(255, 255, 255, 0.05)' }
    },
    y: {
      ticks: { color: '#9ca3af' },
      grid: { color: 'rgba(255, 255, 255, 0.05)' }
    }
  }
}

const connectionColor = computed(() => {
  return trainingStore.connectionStatus === 'connected' ? 'success' : 'danger'
})

const statusAlertColor = computed(() => {
  switch (trainingStore.trainingStatus) {
    case 'running': return 'primary'
    case 'completed': return 'success'
    case 'failed': return 'danger'
    default: return 'secondary'
  }
})

const statusIcon = computed(() => {
  switch (trainingStore.trainingStatus) {
    case 'running': return cilReload
    case 'completed': return cilCheckCircle
    case 'failed': return cilXCircle
    default: return cilPlus
  }
})

const statusTitle = computed(() => {
  switch (trainingStore.trainingStatus) {
    case 'running': return 'Training in Progress'
    case 'completed': return 'Training Complete'
    case 'failed': return 'Training Failed'
    default: return 'Unknown Status'
  }
})

const statusMessage = computed(() => {
  switch (trainingStore.trainingStatus) {
    case 'running': return `Processing epoch ${currentEpoch.value} of ${totalEpochs.value}`
    case 'completed': return 'Model trained successfully and ready for deployment'
    case 'failed': return 'An error occurred during training. Check logs for details.'
    default: return 'Waiting for updates...'
  }
})

function formatMetric(value: number | undefined): string {
  if (value === undefined || value === null) return '-'
  return typeof value === 'number' ? value.toFixed(4) : String(value)
}

function formatDate(dateString: string | undefined): string {
  if (!dateString) return '-'
  try {
    const date = new Date(dateString)
    return date.toLocaleString('en-US', { 
      month: 'short', 
      day: 'numeric', 
      hour: '2-digit', 
      minute: '2-digit' 
    })
  } catch (e) {
    console.error('Error formatting date:', e);
    return dateString;
  }
}

function downloadArtifacts() {
  trainingStore.downloadArtifacts(runId.value)
}

async function loadData() {
  isLoading.value = true;
  error.value = '';
  
  try {
    const data = await trainingStore.loadRunMetrics(runId.value)
    
    if (data) {
      runInfo.value = data.run_info
      
      if (data.epoch_metrics && data.epoch_metrics.length > 0) {
        trainingStore.epochMetrics = data.epoch_metrics
      }
      
      if (data.final_results) {
        trainingStore.finalMetrics = data.final_results
      }
    } else {
      throw new Error('Failed to load training data');
    }
  } catch (err: any) {
    console.error('Error loading training data:', err);
    error.value = err.message || 'An error occurred while loading the training data.';
  } finally {
    isLoading.value = false
  }
}

onMounted(() => {
  loadData();
})

onUnmounted(() => {
  // Don't disconnect socket - keep it alive for navigation
})
</script>

<style scoped>
.dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: currentColor;
}

.metric-box {
  transition: transform 0.2s;
  border: none;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
}

.metric-box:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 16px rgba(99, 102, 241, 0.15);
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

.ccard {
  border: none;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
  background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
}

.ccard-header {
  background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%) !important;
  border-bottom: 2px solid rgba(99, 102, 241, 0.1) !important;
}

.alert-success {
  background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
  border-color: #10b981;
  color: #065f46;
}

.alert-primary {
  background: linear-gradient(135deg, #e0e7ff 0%, #c7d2fe 100%);
  border-color: #6366f1;
  color: #3730a3;
}

.bg-primary.bg-opacity-10 {
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.1) 100%) !important;
}

.bg-success.bg-opacity-10 {
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(52, 211, 153, 0.1) 100%) !important;
}

.bg-info.bg-opacity-10 {
  background: linear-gradient(135deg, rgba(6, 182, 209, 0.1) 0%, rgba(34, 211, 238, 0.1) 100%) !important;
}

.bg-warning.bg-opacity-10 {
  background: linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(251, 191, 36, 0.1) 100%) !important;
}

.progress {
  background: linear-gradient(135deg, #e0e7ff 0%, #c7d2fe 100%);
}
</style>