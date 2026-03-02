<template>
  <CContainer fluid>
    <CRow class="mb-4">
      <CCol>
        <h2 class="text-gradient mb-2">
          <CIcon :icon="cilHistory" class="me-2" />
          Training History
        </h2>
        <p class="text-medium-emphasis">View and analyze all your training runs</p>
      </CCol>
    </CRow>

    <!-- Filters -->
    <CRow class="mb-4">
      <CCol>
        <CCard>
          <CCardBody>
            <CRow class="g-3">
              <CCol md="4">
                <CFormLabel>Status</CFormLabel>
                <CFormSelect v-model="filters.status">
                  <option value="">All Statuses</option>
                  <option value="completed">Completed</option>
                  <option value="running">Running</option>
                  <option value="failed">Failed</option>
                  <option value="pending">Pending</option>
                </CFormSelect>
              </CCol>
              
              <CCol md="4">
                <CFormLabel>Model</CFormLabel>
                <CFormSelect v-model="filters.model">
                  <option value="">All Models</option>
                  <option value="yolov8n">YOLOv8n</option>
                  <option value="yolov8s">YOLOv8s</option>
                  <option value="yolov8m">YOLOv8m</option>
                  <option value="yolov8l">YOLOv8l</option>
                  <option value="yolov8x">YOLOv8x</option>
                </CFormSelect>
              </CCol>
              
              <CCol md="4" class="d-flex align-items-end">
                <CButton 
                  color="primary" 
                  @click="refreshHistory"
                  :disabled="loading"
                >
                  <CIcon v-if="loading" :icon="cilReload" class="me-2 animate-spin" />
                  <CIcon v-else :icon="cilReload" class="me-2" />
                  {{ loading ? 'Loading...' : 'Refresh' }}
                </CButton>
              </CCol>
            </CRow>
          </CCardBody>
        </CCard>
      </CCol>
    </CRow>

    <!-- Loading indicator -->
    <div v-if="loading && filteredRuns.length === 0" class="text-center py-5">
      <CSpinner color="primary" size="lg" class="mb-3" />
      <p class="text-medium-emphasis">Loading training history...</p>
    </div>

    <!-- Error message -->
    <div v-else-if="error" class="alert alert-danger mb-4">
      <CIcon :icon="cilWarning" class="me-2" />
      {{ error }}
      <CButton color="primary" size="sm" @click="refreshHistory" class="ms-2">Retry</CButton>
    </div>

    <!-- Runs Table -->
    <CRow v-else>
      <CCol>
        <CCard>
          <CCardBody>
            <CTable hover responsive align="middle" class="mb-0">
              <CTableHead color="dark">
                <CTableRow>
                  <CTableHeaderCell>Run</CTableHeaderCell>
                  <CTableHeaderCell>Model</CTableHeaderCell>
                  <CTableHeaderCell>Status</CTableHeaderCell>
                  <CTableHeaderCell>mAP50</CTableHeaderCell>
                  <CTableHeaderCell>mAP50-95</CTableHeaderCell>
                  <CTableHeaderCell>Best Epoch</CTableHeaderCell>
                  <CTableHeaderCell>Duration</CTableHeaderCell>
                  <CTableHeaderCell>Date</CTableHeaderCell>
                  <CTableHeaderCell>Actions</CTableHeaderCell>
                </CTableRow>
              </CTableHead>
              <CTableBody>
                <CTableRow v-for="run in filteredRuns" :key="run.id">
                  <CTableDataCell>
                    <div>
                      <div class="fw-semibold">{{ run.run_name || `Run #${run.id}` }}</div>
                      <div class="small text-medium-emphasis">{{ run.project_name || 'N/A' }}</div>
                    </div>
                  </CTableDataCell>
                  <CTableDataCell>
                    <CBadge color="info">{{ run.model_type || 'N/A' }}</CBadge>
                  </CTableDataCell>
                  <CTableDataCell>
                    <CBadge :color="getStatusColor(run.status)">
                      {{ run.status || 'N/A' }}
                    </CBadge>
                  </CTableDataCell>
                  <CTableDataCell>
                    <span :class="getMapClass(run.final_map50)">
                      {{ formatMetric(run.final_map50) }}
                    </span>
                  </CTableDataCell>
                  <CTableDataCell>
                    {{ formatMetric(run.final_map50_95) }}
                  </CTableDataCell>
                  <CTableDataCell>
                    <CBadge v-if="run.best_epoch" color="warning">
                      Epoch {{ run.best_epoch }}
                    </CBadge>
                    <span v-else class="text-medium-emphasis">-</span>
                  </CTableDataCell>
                  <CTableDataCell>
                    {{ formatDuration(run.training_time_seconds) }}
                  </CTableDataCell>
                  <CTableDataCell>
                    <div class="small">{{ formatDate(run.created_at) }}</div>
                  </CTableDataCell>
                  <CTableDataCell>
                    <div class="d-flex gap-1">
                      <router-link 
                        :to="`/runs/${run.id}`" 
                        class="btn btn-sm btn-outline-primary"
                        title="View Details"
                      >
                        <CIcon :icon="cilYen" />
                      </router-link>
                      
                      <a 
                        v-if="run.status === 'completed'"
                        :href="`/api/training/${run.id}/download`"
                        class="btn btn-sm btn-outline-success"
                        title="Download"
                        target="_blank"
                      >
                        <CIcon :icon="cilCloudDownload" />
                      </a>
                    </div>
                  </CTableDataCell>
                </CTableRow>
                <CTableRow v-if="filteredRuns.length === 0">
                  <CTableDataCell colspan="9" class="text-center py-5">
                    <CIcon :icon="cilInbox" size="3xl" class="text-medium-emphasis mb-3" />
                    <p class="text-medium-emphasis">No training runs found</p>
                    <p class="text-medium-emphasis small">Try changing your filters or start a new training run</p>
                  </CTableDataCell>
                </CTableRow>
              </CTableBody>
            </CTable>
          </CCardBody>
        </CCard>
      </CCol>
    </CRow>
  </CContainer>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { CIcon } from '@coreui/icons-vue'
import { cilHistory, cilReload, cilYen, cilCloudDownload, cilInbox, cilWarning } from '@coreui/icons'
import { useTrainingStore } from '../stores/trainingStore'

const trainingStore = useTrainingStore()

const filters = ref({
  status: '',
  model: ''
})

const loading = ref(false);
const error = ref('');

const filteredRuns = computed(() => {
  let runs = trainingStore.runHistory || [];
  
  if (filters.value.status) {
    runs = runs.filter((r: any) => r.status === filters.value.status)
  }
  
  if (filters.value.model) {
    runs = runs.filter((r: any) => r.model_type === filters.value.model)
  }
  
  return runs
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

const getMapClass = (map50: number | null) => {
  if (!map50) return 'text-medium-emphasis'
  if (map50 >= 0.7) return 'text-success fw-bold'
  if (map50 >= 0.5) return 'text-warning fw-bold'
  return 'text-danger fw-bold'
}

const formatMetric = (value: number | null | undefined): string => {
  if (value === null || value === undefined) return '-'
  return typeof value === 'number' ? value.toFixed(4) : String(value)
}

const formatDuration = (seconds: number | null | undefined): string => {
  if (!seconds) return '-'
  
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const secs = seconds % 60
  
  if (hours > 0) return `${hours}h ${minutes}m`
  if (minutes > 0) return `${minutes}m ${secs}s`
  return `${secs}s`
}

const formatDate = (dateString: string): string => {
  if (!dateString) return '-';
  
  try {
    const date = new Date(dateString)
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  } catch (e) {
    console.error('Error formatting date:', e);
    return dateString;
  }
}

async function refreshHistory() {
  loading.value = true;
  error.value = '';
  
  try {
    await trainingStore.loadRunHistory()
  } catch (err: any) {
    console.error('Error loading history:', err);
    error.value = err.message || 'An error occurred while loading the training history.';
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  await refreshHistory();
})
</script>

<style scoped>
.text-gradient {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.animate-spin {
  animation: spin 2s linear infinite;
}

.ccard {
  border: none;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
  background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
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

.btn-outline-success {
  color: #10b981;
  border-color: #10b981;
}

.btn-outline-success:hover {
  background: linear-gradient(135deg, #10b981 0%, #34d399 100%);
  border-color: #10b981;
  color: white;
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

.table {
  --bs-table-bg: transparent;
}

.table-hover tbody tr:hover {
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.05) 0%, rgba(139, 92, 246, 0.05) 100%);
}
</style>