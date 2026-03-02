import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import io, { Socket } from 'socket.io-client'
import axios, { AxiosResponse } from 'axios'

const API_BASE = '/api'
const SOCKET_URL = 'http://localhost:5000'

interface DatasetValidationResult {
  valid: boolean;
  error?: string;
}

interface StartTrainingResult {
  success: boolean;
  runId?: number;
  error?: string;
}

interface TrainingConfig {
  project: string;
  name?: string;
  model: string;
  imgsz: number | string;
  rect?: boolean;
  dataset_yaml: string;
  [key: string]: any; // For hyperparameters
}

export const useTrainingStore = defineStore('training', () => {
  // State
  const socket = ref<Socket | null>(null)
  const currentRunId = ref<number | null>(null)
  const isTrainingActive = ref(false)
  const trainingStatus = ref('')
  const epochMetrics = ref<any[]>([])
  const finalMetrics = ref<any>(null)
  const runHistory = ref<any[]>([])
  const connectionStatus = ref('disconnected')
  
  // Computed
  const latestMetrics = computed(() => {
    if (epochMetrics.value.length === 0) return null
    return epochMetrics.value[epochMetrics.value.length - 1]
  })
  
  const trainingProgress = computed(() => {
    if (!latestMetrics.value || !finalMetrics.value) return 0
    return (latestMetrics.value.epoch / finalMetrics.value.total_epochs) * 100
  })
  
  // Methods
  function connectSocket(runId: number) {
    if (socket.value) {
      socket.value.disconnect()
    }
    
    socket.value = io(SOCKET_URL, {
      transports: ['websocket', 'polling'],
      // Add timeout handling
      timeout: 20000,
      // Reconnection settings
      reconnection: true,
      reconnectionDelay: 1000,
      reconnectionAttempts: 5
    })
    
    socket.value.on('connect', () => {
      connectionStatus.value = 'connected'
      console.log('WebSocket connected')
      
      // Join room for specific run
      socket.value!.emit('join_room', { run_id: runId })
    })
    
    socket.value.on('disconnect', (reason) => {
      connectionStatus.value = 'disconnected'
      console.log('WebSocket disconnected:', reason)
      // If disconnected unexpectedly, try to reconnect to the same run
      if (reason !== 'io client disconnect') {
        setTimeout(() => {
          connectSocket(runId);
        }, 2000);
      }
    })
    
    socket.value.on('epoch_update', (data: any) => {
      console.log('Epoch update:', data)
      // Check if this epoch already exists to prevent duplicates
      const existingIndex = epochMetrics.value.findIndex(m => m.epoch === data.epoch);
      if (existingIndex !== -1) {
        epochMetrics.value[existingIndex] = data;
      } else {
        epochMetrics.value.push(data);
      }
    })
    
    socket.value.on('status_update', (data: any) => {
      console.log('Status update:', data)
      trainingStatus.value = data.status
    })
    
    socket.value.on('training_complete', (data: any) => {
      console.log('Training complete:', data)
      isTrainingActive.value = false
      finalMetrics.value = data.final_metrics
      trainingStatus.value = 'completed'
    })
    
    socket.value.on('training_error', (data: any) => {
      console.log('Training error:', data)
      isTrainingActive.value = false
      trainingStatus.value = 'failed'
      // Show error message to user
      console.error('Training failed:', data.error || 'Unknown error occurred');
    })
    
    socket.value.on('joined', (data: any) => {
      console.log('Joined room:', data)
    })
  }
  
  function disconnectSocket() {
    if (socket.value) {
      socket.value.disconnect()
      socket.value = null
    }
  }
  
  async function validateDataset(yamlContent: string): Promise<DatasetValidationResult> {
    try {
      const response: AxiosResponse<DatasetValidationResult> = await axios.post(`${API_BASE}/validate-dataset`, { 
        yaml_content: yamlContent 
      });
      return { valid: response.data.valid, error: response.data.error }
    } catch (error: any) {
      console.error('Dataset validation error:', error);
      return { 
        valid: false, 
        error: error.response?.data?.error || 'Validation failed' 
      }
    }
  }
  
  async function startTraining(config: TrainingConfig): Promise<StartTrainingResult> {
    try {
      // Ensure imgsz is a number when sending to backend
      const payload = {
        ...config,
        imgsz: Number(config.imgsz)
      };
      
      const response: AxiosResponse<any> = await axios.post(`${API_BASE}/training/start`, payload)
      
      if (response.data.success) {
        currentRunId.value = response.data.run_id
        isTrainingActive.value = true
        trainingStatus.value = 'running'
        epochMetrics.value = []
        
        // Connect to WebSocket for real-time updates
        connectSocket(response.data.run_id)
        
        return { success: true, runId: response.data.run_id }
      } else {
        return { success: false, error: response.data.error }
      }
    } catch (error: any) {
      console.error('Error starting training:', error);
      return { 
        success: false, 
        error: error.response?.data?.error || 'Failed to start training' 
      }
    }
  }
  
  async function checkTrainingStatus(): Promise<any> {
    try {
      const response = await axios.get(`${API_BASE}/training/status`)
      return response.data
    } catch (error: any) {
      console.error('Failed to check status:', error)
      return { active: false }
    }
  }
  
  async function loadRunMetrics(runId: number): Promise<any> {
    try {
      const response = await axios.get(`${API_BASE}/training/${runId}/metrics`)
      return response.data
    } catch (error: any) {
      console.error('Failed to load metrics:', error)
      return null
    }
  }
  
  async function loadRunHistory(): Promise<void> {
    try {
      const response = await axios.get(`${API_BASE}/runs/history`)
      runHistory.value = response.data.runs || []
    } catch (error: any) {
      console.error('Failed to load history:', error)
      // Set to empty array if there's an error so UI doesn't break
      runHistory.value = [];
    }
  }
  
  async function getAnalysis(runId: number): Promise<any> {
    try {
      const response = await axios.get(`${API_BASE}/analysis/${runId}`)
      return response.data
    } catch (error: any) {
      console.error('Failed to get analysis:', error)
      return null
    }
  }
  
  function downloadArtifacts(runId: number) {
    window.open(`${API_BASE}/training/${runId}/download`, '_blank')
  }
  
  // Check for active training on mount
  async function initialize() {
    await loadRunHistory()
    const status = await checkTrainingStatus()
    
    if (status.active && status.run_id) {
      isTrainingActive.value = true
      currentRunId.value = status.run_id
      connectSocket(status.run_id)
    }
  }
  
  return {
    // State
    socket,
    currentRunId,
    isTrainingActive,
    trainingStatus,
    epochMetrics,
    finalMetrics,
    runHistory,
    connectionStatus,
    // Computed
    latestMetrics,
    trainingProgress,
    // Methods
    connectSocket,
    disconnectSocket,
    validateDataset,
    startTraining,
    checkTrainingStatus,
    loadRunMetrics,
    loadRunHistory,
    getAnalysis,
    downloadArtifacts,
    initialize
  }
})