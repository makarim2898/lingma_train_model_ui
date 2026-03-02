<template>
  <CContainer fluid>
    <!-- Header -->
    <CRow class="mb-4">
      <CCol>
        <div class="d-flex justify-content-between align-items-center">
          <div>
            <router-link to="/history" class="btn btn-sm btn-outline-primary me-2">
              <CIcon :icon="cilArrowLeft" class="me-1" />
              Back to History
            </router-link>
            <h2 class="text-gradient mt-3 mb-1">Training Results</h2>
            <p class="text-medium-emphasis mb-0">
              Run #{{ runId }} • {{ runInfo?.run_name || `Run #${runId}` }}
            </p>
          </div>
          
          <div class="d-flex gap-2">
            <CButton 
              v-if="runInfo?.status === 'completed'" 
              color="success" 
              @click="downloadArtifacts"
            >
              <CIcon :icon="cilCloudDownload" class="me-2" />
              Download Artifacts
            </CButton>
          </div>
        </div>
      </CCol>
    </CRow>

    <!-- Loading -->
    <div v-if="isLoading" class="text-center py-5">
      <CSpinner color="primary" size="lg" class="mb-3" />
      <p class="text-medium-emphasis">Loading results...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="text-center py-5">
      <CIcon :icon="cilXCircle" size="3xl" class="text-danger mb-3" />
      <h4>Failed to load results</h4>
      <p class="text-medium-emphasis">{{ error }}</p>
      <CButton color="primary" @click="loadData">Retry</CButton>
    </div>

    <!-- Content -->
    <div v-else-if="runData">
      <!-- Status Banner -->
      <CAlert :color="statusColor" class="mb-4">
        <div class="d-flex align-items-center">
          <CIcon :icon="statusIcon" size="lg" class="me-3" />
          <div>
            <strong>{{ runInfo?.status?.toUpperCase() || 'UNKNOWN' }}</strong>
            <p class="mb-0 small">{{ statusMessage }}</p>
          </div>
        </div>
      </CAlert>

      <!-- Metrics Overview -->
      <CRow class="g-4 mb-4">
        <CCol md="3">
          <CCard class="metric-card">
            <CCardBody>
              <div class="text-center">
                <div class="text-medium-emphasis small mb-2">Final mAP50</div>
                <div class="display-6 fw-bold" :class="getMapColor(finalMetrics.map50)">
                  {{ formatMetric(finalMetrics.map50) }}
                </div>
              </div>
            </CCardBody>
          </CCard>
        </CCol>

        <CCol md="3">
          <CCard class="metric-card">
            <CCardBody>
              <div class="text-center">
                <div class="text-medium-emphasis small mb-2">Final mAP50-95</div>
                <div class="display-6 fw-bold text-info">
                  {{ formatMetric(finalMetrics.map50_95) }}
                </div>
              </div>
            </CCardBody>
          </CCard>
        </CCol>

        <CCol md="3">
          <CCard class="metric-card">
            <CCardBody>
              <div class="text-center">
                <div class="text-medium-emphasis small mb-2">Best Epoch</div>
                <div class="display-6 fw-bold text-warning">
                  {{ finalMetrics.best_epoch || '-' }}
                </div>
              </div>
            </CCardBody>
          </CCard>
        </CCol>

        <CCol md="3">
          <CCard class="metric-card">
            <CCardBody>
              <div class="text-center">
                <div class="text-medium-emphasis small mb-2">Training Time</div>
                <div class="display-6 fw-bold text-success">
                  {{ formatDuration(runData.final_results?.training_time_seconds) }}
                </div>
              </div>
            </CCardBody>
          </CCard>
        </CCol>
      </CRow>

      <!-- Detailed Metrics -->
      <CRow class="g-4 mb-4">
        <CCol lg="6">
          <CCard>
            <CCardHeader class="border-bottom">
              <h6 class="mb-0">
                <CIcon :icon="cilTag" class="me-2" style="color: #6366f1;" />
                Performance Metrics
              </h6>
            </CCardHeader>
            <CCardBody>
              <div class="row g-3">
                <div class="col-6">
                  <div class="p-3 bg-primary bg-opacity-10 rounded-3">
                    <div class="text-medium-emphasis small">Precision</div>
                    <div class="fs-4 fw-bold text-primary">
                      {{ formatMetric(finalMetrics.precision) }}
                    </div>
                  </div>
                </div>
                
                <div class="col-6">
                  <div class="p-3 bg-success bg-opacity-10 rounded-3">
                    <div class="text-medium-emphasis small">Recall</div>
                    <div class="fs-4 fw-bold text-success">
                      {{ formatMetric(finalMetrics.recall) }}
                    </div>
                  </div>
                </div>
                
                <div class="col-6">
                  <div class="p-3 bg-info bg-opacity-10 rounded-3">
                    <div class="text-medium-emphasis small">Total Epochs</div>
                    <div class="fs-4 fw-bold text-info">
                      {{ runData.final_results?.total_epochs || '-' }}
                    </div>
                  </div>
                </div>
                
                <div class="col-6">
                  <div class="p-3 bg-warning bg-opacity-10 rounded-3">
                    <div class="text-medium-emphasis small">Best mAP50</div>
                    <div class="fs-4 fw-bold text-warning">
                      {{ formatMetric(finalMetrics.best_map50) }}
                    </div>
                  </div>
                </div>
              </div>
            </CCardBody>
          </CCard>
        </CCol>

        <CCol lg="6">
          <CCard>
            <CCardHeader class="border-bottom">
              <h6 class="mb-0">
                <CIcon :icon="cilSettings" class="me-2" style="color: #a855f7;" />
                Configuration
              </h6>
            </CCardHeader>
            <CCardBody>
              <div class="mb-3">
                <div class="text-medium-emphasis small">Model Architecture</div>
                <div class="fw-semibold">{{ runInfo?.model_type || 'N/A' }}</div>
              </div>

              <div class="mb-3">
                <div class="text-medium-emphasis small">Image Size</div>
                <div class="fw-semibold">{{ runInfo?.image_size || '-' }} px</div>
              </div>

              <div class="mb-3">
                <div class="text-medium-emphasis small">Rectangular Training</div>
                <div class="fw-semibold">{{ runInfo?.rectangular ? 'Enabled' : 'Disabled' }}</div>
              </div>

              <div class="mb-3">
                <div class="text-medium-emphasis small">Project</div>
                <div class="fw-semibold">{{ runInfo?.project_name || 'N/A' }}</div>
              </div>

              <div class="mb-3">
                <div class="text-medium-emphasis small">Started At</div>
                <div class="fw-semibold">{{ formatDate(runInfo?.created_at) }}</div>
              </div>

              <div v-if="runInfo?.completed_at" class="mb-3">
                <div class="text-medium-emphasis small">Completed At</div>
                <div class="fw-semibold">{{ formatDate(runInfo?.completed_at) }}</div>
              </div>
            </CCardBody>
          </CCard>
        </CCol>
      </CRow>

      <!-- Charts -->
      <CRow class="g-4 mb-4">
        <CCol lg="8">
          <CCard>
            <CCardHeader class="border-bottom">
              <h6 class="mb-0">
                <CIcon :icon="cilChartLine" class="me-2" style="color: #10b981;" />
                Training Curves
              </h6>
            </CCardHeader>
            <CCardBody>
              <LineChart 
                v-if="lossChartData.labels.length > 0"
                :data="lossChartData"
                :options="chartOptions"
              />
              <div v-else class="text-center py-4 text-medium-emphasis">
                No chart data available
              </div>
            </CCardBody>
          </CCard>
        </CCol>

        <CCol lg="4">
          <CCard>
            <CCardHeader class="border-bottom">
              <h6 class="mb-0">
                <CIcon :icon="cilPuzzle" class="me-2" style="color: #ef4444;" />
                AI Analysis
              </h6>
            </CCardHeader>
            <CCardBody v-if="analysis">
              <div v-if="analysis.analysis?.issues && analysis.analysis.issues.length > 0">
                <h6 class="fw-semibold mb-3 text-danger">
                  <CIcon :icon="cilWarning" class="me-2" />
                  Detected Issues
                </h6>
                <ul class="mb-4">
                  <li v-for="(issue, idx) in analysis.analysis.issues" :key="idx" class="mb-2">
                    {{ issue }}
                  </li>
                </ul>

                <h6 class="fw-semibold mb-3 text-success">
                  <CIcon :icon="cilLightbulb" class="me-2" />
                  Recommendations
                </h6>
                <ul>
                  <li v-for="(rec, idx) in analysis.analysis.recommendations" :key="idx" class="mb-2">
                    {{ rec }}
                  </li>
                </ul>
              </div>
              
              <div v-else class="text-center py-4">
                <CIcon :icon="cilCheckCircle" size="3xl" class="text-success mb-3" />
                <p class="fw-semibold">No issues detected!</p>
                <p class="small text-medium-emphasis">Your model trained successfully without any problems.</p>
              </div>
            </CCardBody>
            <CCardBody v-else-if="analysisError" class="text-center py-4">
              <CIcon :icon="cilWarning" size="3xl" class="text-warning mb-3" />
              <p class="fw-semibold">Could not load analysis</p>
              <p class="small text-medium-emphasis">{{ analysisError }}</p>
            </CCardBody>
            <CCardBody v-else class="text-center py-4">
              <CSpinner color="primary" size="sm" class="me-2" />
              <p class="small text-medium-emphasis">Loading analysis...</p>
            </CCardBody>
          </CCard>
        </CCol>
      </CRow>

      <!-- Epoch Table -->
      <CRow>
        <CCol>
          <CCard>
            <CCardHeader class="border-bottom d-flex justify-content-between align-items-center">
              <h6 class="mb-0">
                <CIcon :icon="cilList" class="me-2" style="color: #f59e0b;" />
                All Epochs
              </h6>
              <CBadge color="info">{{ epochMetrics.length }} epochs</CBadge>
            </CCardHeader>
            <CCardBody>
              <CTable hover responsive small striped>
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
                  <CTableRow v-for="metric in epochMetrics" :key="metric.epoch">
                    <CTableDataCell>
                      <CBadge :color="metric.epoch === finalMetrics.best_epoch ? 'warning' : 'info'">
                        {{ metric.epoch }}
                        <span v-if="metric.epoch === finalMetrics.best_epoch" class="ms-1">⭐</span>
                      </CBadge>
                    </CTableDataCell>
                    <CTableDataCell>{{ formatMetric(metric.train_loss) }}</CTableDataCell>
                    <CTableDataCell>{{ formatMetric(metric.val_loss) }}</CTableDataCell>
                    <CTableDataCell>{{ formatMetric(metric.map50) }}</CTableDataCell>
                    <CTableDataCell>{{ formatMetric(metric.map50_95) }}</CTableDataCell>
                    <CTableDataCell>{{ formatMetric(metric.precision) }}</CTableDataCell>
                    <CTableDataCell>{{ formatMetric(metric.recall) }}</CTableDataCell>
                  </CTableRow>
                  <CTableRow v-if="epochMetrics.length === 0">
                    <CTableDataCell colspan="7" class="text-center text-medium-emphasis">
                      No epoch data available
                    </CTableDataCell>
                  </CTableRow>
                </CTableBody>
              </CTable>
            </CCardBody>
          </CCard>
        </CCol>
      </CRow>
    </div>

    <!-- Error State when no run data -->
    <div v-else-if="!isLoading && !error" class="text-center py-5">
      <CIcon :icon="cilXCircle" size="3xl" class="text-danger mb-3" />
      <h4>No results found</h4>
      <p class="text-medium-emphasis">The requested training run does not exist.</p>
      <router-link to="/history" class="btn btn-primary">Go to History</router-link>
    </div>
  </CContainer>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { CIcon } from '@coreui/icons-vue'
import LineChart from '@coreui/vue-chartjs'
import { cilArrowLeft, cilCloudDownload, cilTag, cilSettings, cilChartLine, cilPuzzle, cilWarning, cilLightbulb, cilCheckCircle, cilList, cilXCircle } from '@coreui/icons'
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from 'chart.js'
import { useTrainingStore } from '../stores/trainingStore'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend)

const route = useRoute()
const trainingStore = useTrainingStore()

const runId = computed(() => Number(route.params.runId))
const isLoading = ref(true)
const error = ref('')
const runData = ref<any>(null)
const analysis = ref<any>(null)
const analysisError = ref('')

const runInfo = computed(() => runData.value?.run_info)
const epochMetrics = computed(() => runData.value?.epoch_metrics || [])
const finalMetrics = computed(() => (runData.value?.final_results ? {
  map50: runData.value?.final_results?.final_map50 || 0,
  map50_95: runData.value?.final_results?.final_map50_95 || 0,
  precision: runData.value?.final_results?.final_precision || 0,
  recall: runData.value?.final_results?.final_recall || 0,
  best_epoch: runData.value?.final_results?.best_epoch || 1,
  best_map50: runData.value?.final_results?.best_map50 || 0
} : {
  map50: 0,
  map50_95: 0,
  precision: 0,
  recall: 0,
  best_epoch: 1,
  best_map50: 0
}))

const lossChartData = computed(() => {
  if (!epochMetrics.value || !Array.isArray(epochMetrics.value)) {
    return {
      labels: [],
      datasets: []
    };
  }

  return {
    labels: epochMetrics.value.map(m => `Epoch ${m.epoch}`),
    datasets: [
      {
        label: 'Train Loss',
        data: epochMetrics.value.map(m => m.train_loss),
        borderColor: 'rgb(99, 102, 241)',
        backgroundColor: 'rgba(99, 102, 241, 0.1)',
        tension: 0.4
      },
      {
        label: 'Validation Loss',
        data: epochMetrics.value.map(m => m.val_loss),
        borderColor: 'rgb(168, 85, 247)',
        backgroundColor: 'rgba(168, 85, 247, 0.1)',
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

const statusColor = computed(() => {
  switch (runInfo.value?.status) {
    case 'completed': return 'success'
    case 'failed': return 'danger'
    default: return 'secondary'
  }
})

const statusIcon = computed(() => {
  switch (runInfo.value?.status) {
    case 'completed': return cilCheckCircle
    case 'failed': return cilXCircle
    default: return cilCheckCircle
  }
})

const statusMessage = computed(() => {
  if (runInfo.value?.status === 'completed') {
    return 'Model trained successfully and achieved good performance.'
  } else if (runInfo.value?.status === 'failed') {
    return runInfo.value?.error_message || 'Training failed due to an error.'
  }
  return 'Training status unknown.'
})

const getMapColor = (map50: number | null) => {
  if (!map50) return 'text-medium-emphasis'
  if (map50 >= 0.7) return 'text-success'
  if (map50 >= 0.5) return 'text-warning'
  return 'text-danger'
}

const formatMetric = (value: number | undefined | null): string => {
  if (value === null || value === undefined || isNaN(Number(value))) return '-'
  return typeof value === 'number' ? value.toFixed(4) : String(value)
}

const formatDuration = (seconds: number | undefined | null): string => {
  if (!seconds || isNaN(Number(seconds))) return '-'
  
  const num = Number(seconds);
  const hours = Math.floor(num / 3600)
  const minutes = Math.floor((num % 3600) / 60)
  const secs = num % 60
  
  if (hours > 0) return `${hours}h ${minutes}m`
  if (minutes > 0) return `${minutes}m ${secs}s`
  return `${secs}s`
}

const formatDate = (dateString: string | undefined): string => {
  if (!dateString) return '-'
  try {
    const date = new Date(dateString)
    return date.toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  } catch (e) {
    console.error('Error formatting date:', e)
    return dateString
  }
}

function downloadArtifacts() {
  trainingStore.downloadArtifacts(runId.value)
}

async function loadData() {
  isLoading.value = true
  error.value = ''
  
  try {
    // Load run data
    const data = await trainingStore.loadRunMetrics(runId.value)
    
    if (data) {
      runData.value = data
      
      // Load analysis
      try {
        analysis.value = await trainingStore.getAnalysis(runId.value)
      } catch (analysisErr: any) {
        console.error('Error loading analysis:', analysisErr)
        analysisError.value = analysisErr.message || 'Failed to load analysis'
      }
    } else {
      throw new Error('Failed to load run data')
    }
  } catch (err: any) {
    console.error('Error loading run details:', err)
    error.value = err.message || 'Failed to load run details'
  } finally {
    isLoading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.metric-card {
  transition: transform 0.2s;
  border: none;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
  background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
}

.metric-card:hover {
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

.alert-danger {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  border-color: #ef4444;
  color: #991b1b;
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

.text-purple {
  color: #a855f7 !important;
}
</style>