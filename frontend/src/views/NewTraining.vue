<template>
  <CContainer fluid>
    <CRow class="mb-4">
      <CCol>
        <router-link to="/" class="btn btn-sm btn-outline-primary me-2">
          <CIcon :icon="cilArrowLeft" class="me-1" />
          Back
        </router-link>
        <span class="text-medium-emphasis">Configure your training run</span>
      </CCol>
    </CRow>

    <CRow>
      <CCol lg="8">
        <CCard>
          <CCardHeader class="border-bottom">
            <h5 class="mb-0">
              <CIcon :icon="cilSettings" class="me-2" style="color: #6366f1;" />
              Training Configuration
            </h5>
          </CCardHeader>
          <CCardBody>
            <CForm @submit.prevent="handleSubmit">
              <!-- Step 1: Dataset -->
              <div class="mb-4">
                <h6 class="mb-3" style="color: #6366f1;">Step 1: Dataset Configuration</h6>
                
                <div class="mb-2">
                  <span class="fw-semibold">Dataset YAML</span>
                  <CBadge color="danger" class="ms-2">Required</CBadge>
                </div>
                <CFormText class="mb-2">Paste your data.yaml content below. Must include: train, val, nc, names</CFormText>
                <CFormTextarea
                  v-model="formData.dataset_yaml"
                  rows="8"
                  placeholder="train: /path/to/train/images
val: /path/to/val/images
nc: 3
names: ['class1', 'class2', 'class3']"
                  :invalid="!!validationErrors.dataset_yaml"
                  @blur="validateDataset"
                />
                <CFormFeedback invalid>{{ validationErrors.dataset_yaml }}</CFormFeedback>
                
                <CAlert v-if="datasetValid" color="success" class="mt-2">
                  <CIcon :icon="cilCheck" class="me-2" />
                  Dataset YAML is valid! Classes: {{ datasetInfo?.names?.length }}
                </CAlert>
              </div>

              <!-- Step 2: Required Parameters -->
              <div class="mb-4">
                <h6 class="mb-3" style="color: #6366f1;">Step 2: Required Parameters</h6>
                
                <CRow class="g-3">
                  <CCol md="6">
                    <div class="mb-2">
                      <span class="fw-semibold">Project Name</span>
                      <CBadge color="danger" class="ms-2">Required</CBadge>
                    </div>
                    <CFormInput
                      v-model="formData.project"
                      placeholder="my-project"
                      :invalid="!!validationErrors.project"
                      @input="clearError('project')"
                    />
                    <CFormFeedback invalid>{{ validationErrors.project }}</CFormFeedback>
                  </CCol>

                  <CCol md="6">
                    <div class="mb-2">
                      <span class="fw-semibold">Run Name</span>
                      <CBadge color="secondary" class="ms-2">Optional</CBadge>
                    </div>
                    <CFormInput
                      v-model="formData.name"
                      placeholder="train_001 (auto-generated if empty)"
                      @input="clearError('name')"
                    />
                  </CCol>

                  <CCol md="6">
                    <div class="mb-2">
                      <span class="fw-semibold">Model Architecture</span>
                      <CBadge color="danger" class="ms-2">Required</CBadge>
                    </div>
                    <CFormSelect
                      v-model="formData.model"
                      :invalid="!!validationErrors.model"
                      @change="clearError('model')"
                    >
                      <option value="yolov8n">YOLOv8n (Nano) - Fastest</option>
                      <option value="yolov8s">YOLOv8s (Small) - Balanced</option>
                      <option value="yolov8m">YOLOv8m (Medium) - Good accuracy</option>
                      <option value="yolov8l">YOLOv8l (Large) - High accuracy</option>
                      <option value="yolov8x">YOLOv8x (Extra Large) - Best accuracy</option>
                    </CFormSelect>
                    <CFormFeedback invalid>{{ validationErrors.model }}</CFormFeedback>
                  </CCol>

                  <CCol md="6">
                    <div class="mb-2">
                      <span class="fw-semibold">Image Size</span>
                      <CBadge color="danger" class="ms-2">Required</CBadge>
                    </div>
                    <CFormInput
                      v-model.number="formData.imgsz"
                      type="number"
                      placeholder="640"
                      :invalid="!!validationErrors.imgsz"
                      @input="clearError('imgsz')"
                    />
                    <CFormFeedback invalid>{{ validationErrors.imgsz }}</CFormFeedback>
                  </CCol>

                  <CCol md="12">
                    <CFormCheck
                      v-model="formData.rect"
                      label="Use rectangular training (variable aspect ratios)"
                    />
                  </CCol>
                </CRow>
              </div>

              <!-- Step 3: Optional Hyperparameters -->
              <div class="mb-4">
                <h6 class="mb-3" style="color: #6366f1;">
                  <span>Step 3: Optional Hyperparameters</span>
                  <CBadge color="info" class="ms-2">Leave empty for defaults</CBadge>
                </h6>
                
                <CRow class="g-3">
                  <CCol md="4">
                    <CFormLabel>Epochs</CFormLabel>
                    <CFormInput
                      v-model.number="formData.epochs"
                      type="number"
                      placeholder="100"
                    />
                  </CCol>

                  <CCol md="4">
                    <CFormLabel>Batch Size</CFormLabel>
                    <CFormInput
                      v-model.number="formData.batch"
                      type="number"
                      placeholder="16"
                    />
                  </CCol>

                  <CCol md="4">
                    <CFormLabel>Optimizer</CFormLabel>
                    <CFormSelect v-model="formData.optimizer">
                      <option value="">Auto (default)</option>
                      <option value="SGD">SGD</option>
                      <option value="Adam">Adam</option>
                      <option value="AdamW">AdamW</option>
                    </CFormSelect>
                  </CCol>

                  <CCol md="3">
                    <CFormLabel>Initial LR (lr0)</CFormLabel>
                    <CFormInput
                      v-model.number="formData.lr0"
                      type="number"
                      step="0.0001"
                      placeholder="0.01"
                    />
                  </CCol>

                  <CCol md="3">
                    <CFormLabel>Final LR (lrf)</CFormLabel>
                    <CFormInput
                      v-model.number="formData.lrf"
                      type="number"
                      step="0.0001"
                      placeholder="0.01"
                    />
                  </CCol>

                  <CCol md="3">
                    <CFormLabel>Weight Decay</CFormLabel>
                    <CFormInput
                      v-model.number="formData.weight_decay"
                      type="number"
                      step="0.0001"
                      placeholder="0.0005"
                    />
                  </CCol>

                  <CCol md="3">
                    <CFormLabel>Patience</CFormLabel>
                    <CFormInput
                      v-model.number="formData.patience"
                      type="number"
                      placeholder="100"
                    />
                  </CCol>
                </CRow>
              </div>

              <!-- Action Buttons -->
              <div class="d-flex gap-2">
                <CButton 
                  type="submit" 
                  color="primary" 
                  size="lg"
                  :disabled="isStarting || !canSubmit"
                  class="px-4"
                >
                  <CIcon v-if="isStarting" :icon="cilReload" class="me-2 animate-spin" />
                  <CIcon v-else :icon="cilYen" class="me-2" />
                  {{ isStarting ? 'Starting...' : 'Start Training' }}
                </CButton>
                
                <CButton type="button" color="secondary" @click="resetForm">
                  Reset
                </CButton>
              </div>
            </CForm>
          </CCardBody>
        </CCard>
      </CCol>

      <!-- Preview Panel -->
      <CCol lg="4">
        <CCard class="sticky-top" style="top: 2rem;">
          <CCardHeader class="border-bottom">
            <h6 class="mb-0">
              <CIcon :icon="cilYen" class="me-2" style="color: #06b6d1;" />
              Configuration Preview
            </h6>
          </CCardHeader>
          <CCardBody>
            <h6 class="fw-semibold mb-3">Summary</h6>
            
            <div class="mb-3">
              <div class="text-medium-emphasis small">Model</div>
              <div class="fw-semibold">{{ formData.model || '-' }}</div>
            </div>

            <div class="mb-3">
              <div class="text-medium-emphasis small">Project</div>
              <div class="fw-semibold">{{ formData.project || '-' }}</div>
            </div>

            <div class="mb-3">
              <div class="text-medium-emphasis small">Run Name</div>
              <div class="fw-semibold">{{ formData.name || 'Auto-generated' }}</div>
            </div>

            <div class="mb-3">
              <div class="text-medium-emphasis small">Image Size</div>
              <div class="fw-semibold">{{ formData.imgsz || '-' }} px</div>
            </div>

            <div class="mb-3">
              <div class="text-medium-emphasis small">Rectangular</div>
              <div class="fw-semibold">{{ formData.rect ? 'Yes' : 'No' }}</div>
            </div>

            <CHr />

            <h6 class="fw-semibold mb-3">Hyperparameters</h6>
            
            <div v-for="(value, key) in hyperparams" :key="key" class="mb-2 d-flex justify-content-between">
              <span class="text-medium-emphasis small">{{ formatParamName(key) }}</span>
              <span class="fw-semibold small">{{ value || 'default' }}</span>
            </div>

            <CAlert v-if="errorMessage" color="danger" class="mt-3">
              <CIcon :icon="cilWarning" class="me-2" />
              {{ errorMessage }}
            </CAlert>
          </CCardBody>
        </CCard>
      </CCol>
    </CRow>
  </CContainer>
</template>

<script setup lang="ts">
import { ref, computed, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { CIcon } from '@coreui/icons-vue'
import { 
  cilArrowLeft, 
  cilSettings, 
  cilCheck, 
  cilReload, 
  cilYen, 
  cilWarning 
} from '@coreui/icons'
import { useTrainingStore } from '../stores/trainingStore'

const router = useRouter()
const trainingStore = useTrainingStore()

const formData = reactive({
  project: '',
  name: '',
  model: 'yolov8n',
  imgsz: 640,
  rect: false,
  dataset_yaml: '',
  epochs: undefined as number | undefined,
  batch: undefined as number | undefined,
  optimizer: '',
  lr0: undefined as number | undefined,
  lrf: undefined as number | undefined,
  weight_decay: undefined as number | undefined,
  patience: undefined as number | undefined
})

const validationErrors = reactive<Record<string, string>>({})
const datasetValid = ref(false)
const datasetInfo = ref<any>(null)
const isStarting = ref(false)
const errorMessage = ref('')

const hyperparams = computed(() => ({
  epochs: formData.epochs,
  batch: formData.batch,
  optimizer: formData.optimizer,
  lr0: formData.lr0,
  lrf: formData.lrf,
  weight_decay: formData.weight_decay,
  patience: formData.patience
}))

const canSubmit = computed(() => {
  return formData.project && formData.model && formData.imgsz && datasetValid.value
})

async function validateDataset() {
  if (!formData.dataset_yaml.trim()) {
    validationErrors.dataset_yaml = 'Dataset YAML is required'
    datasetValid.value = false
    datasetInfo.value = null
    return
  }

  const result = await trainingStore.validateDataset(formData.dataset_yaml)
  
  if (result.valid) {
    validationErrors.dataset_yaml = ''
    datasetValid.value = true
    // Parse the dataset info from the YAML to extract class names
    try {
      // Simple parsing of YAML content to extract names
      const lines = formData.dataset_yaml.split('\n');
      const namesLine = lines.find(line => line.trim().startsWith('names:'));
      if (namesLine) {
        // Extract the names array - simple approach assuming standard format
        const namesMatch = namesLine.match(/names:\s*(\[.*?\]|.+)$/);
        if (namesMatch) {
          let namesStr = namesMatch[1].trim();
          if (namesStr.startsWith('[') && namesStr.endsWith(']')) {
            // It's an array format like ['class1', 'class2', 'class3']
            try {
              const parsedNames = JSON.parse(namesStr.replace(/'/g, '"'));
              datasetInfo.value = { names: parsedNames };
            } catch (e) {
              // If JSON parse fails, try a different approach
              const extractedNames = namesStr.substring(1, namesStr.length - 1) // Remove brackets
                               .split(',')
                               .map(item => item.trim().replace(/^'|^"|"$|'$/g, '')); // Remove quotes
              datasetInfo.value = { names: extractedNames };
            }
          } else {
            // Handle multiline format - find the next lines that contain the array
            const namesIndex = lines.indexOf(namesLine);
            const namesArray = [];
            for (let i = namesIndex + 1; i < lines.length; i++) {
              const line = lines[i].trim();
              if (line.startsWith('- ')) {
                namesArray.push(line.substring(2).trim());
              } else if (line === '' || line.startsWith('#')) {
                continue;
              } else {
                break; // End of names array
              }
            }
            if (namesArray.length > 0) {
              datasetInfo.value = { names: namesArray };
            } else {
              datasetInfo.value = { names: [] }; // Default fallback
            }
          }
        } else {
          datasetInfo.value = { names: [] }; // Default fallback
        }
      } else {
        datasetInfo.value = { names: [] }; // Default fallback
      }
    } catch (e) {
      console.error('Error parsing dataset info:', e);
      datasetInfo.value = { names: [] }; // Default fallback
    }
  } else {
    validationErrors.dataset_yaml = result.error || 'Invalid YAML'
    datasetValid.value = false
    datasetInfo.value = null
  }
}

function formatParamName(key: string): string {
  const names: Record<string, string> = {
    epochs: 'Epochs',
    batch: 'Batch Size',
    optimizer: 'Optimizer',
    lr0: 'Initial LR',
    lrf: 'Final LR',
    weight_decay: 'Weight Decay',
    patience: 'Patience'
  }
  return names[key] || key
}

function clearError(field: string) {
  if (validationErrors[field]) {
    delete validationErrors[field];
  }
}

function resetForm() {
  Object.assign(formData, {
    project: '',
    name: '',
    model: 'yolov8n',
    imgsz: 640,
    rect: false,
    dataset_yaml: '',
    epochs: undefined,
    batch: undefined,
    optimizer: '',
    lr0: undefined,
    lrf: undefined,
    weight_decay: undefined,
    patience: undefined
  });
  
  Object.keys(validationErrors).forEach(key => {
    delete validationErrors[key];
  });
  
  datasetValid.value = false
  datasetInfo.value = null
  errorMessage.value = ''
}

async function handleSubmit() {
  // Clear any previous error messages
  errorMessage.value = '';
  Object.keys(validationErrors).forEach(key => {
    delete validationErrors[key];
  });

  // Validate required fields
  let isValid = true;
  
  if (!formData.project.trim()) {
    validationErrors.project = 'Project name is required';
    isValid = false;
  }
  
  if (!formData.model) {
    validationErrors.model = 'Model is required';
    isValid = false;
  }
  
  if (!formData.imgsz || formData.imgsz <= 0) {
    validationErrors.imgsz = 'Valid image size is required';
    isValid = false;
  }

  if (!formData.dataset_yaml.trim()) {
    validationErrors.dataset_yaml = 'Dataset YAML is required';
    isValid = false;
  }
  
  if (!datasetValid.value) {
    await validateDataset();
    if (!datasetValid.value) {
      isValid = false;
    }
  }
  
  if (!isValid) {
    return;
  }

  isStarting.value = true;

  try {
    const result = await trainingStore.startTraining({
      ...formData,
      dataset_yaml: formData.dataset_yaml
    })

    if (result.success && result.runId) {
      // Redirect to monitoring page
      router.push(`/monitor/${result.runId}`)
    } else {
      errorMessage.value = result.error || 'Failed to start training'
    }
  } catch (error: any) {
    errorMessage.value = error.message || 'An unexpected error occurred'
  } finally {
    isStarting.value = false
  }
}
</script>

<style scoped>
.sticky-top {
  z-index: 100;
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

.ccard {
  border: none;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
  background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
}

.ccard-header {
  background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%) !important;
  border-bottom: 2px solid rgba(99, 102, 241, 0.1) !important;
}

.form-control:focus,
.form-select:focus {
  border-color: #6366f1;
  box-shadow: 0 0 0 0.2rem rgba(99, 102, 241, 0.25);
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
</style>