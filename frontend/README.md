# YOLO Training Studio Frontend

This is a Vue.js frontend application for training YOLO (You Only Look Once) machine learning models with real-time monitoring capabilities.

## Improvements Made

### 1. Enhanced Error Handling
- Improved error handling in the Pinia store with proper type definitions
- Added comprehensive error boundaries in all major components
- Implemented proper error display for API failures
- Added retry mechanisms for failed API calls

### 2. Better Type Safety
- Added TypeScript interfaces for API responses
- Improved type annotations throughout the application
- Added type checking for store properties and methods
- Fixed potential null reference errors

### 3. Improved User Experience
- Added loading states for all asynchronous operations
- Implemented proper feedback for user actions
- Added error recovery options (retry buttons, fallback displays)
- Improved responsive design for different screen sizes

### 4. Real-time Connection Management
- Enhanced WebSocket connection handling with reconnection logic
- Better disconnection detection and notification
- Improved event handling to prevent duplicate entries
- Added timeout configuration for WebSocket connections

### 5. Component-Specific Fixes
- **NewTraining.vue**: Better form validation and error clearing
- **TrainingMonitor.vue**: Added error state handling and retry functionality
- **RunHistory.vue**: Added loading indicators and error handling
- **RunDetails.vue**: Comprehensive error handling for missing data
- **Dashboard.vue**: Improved initialization logic

### 6. Build Configuration
- Enhanced Vite configuration with better proxy settings
- Added error logging for proxy requests
- Increased chunk size warning limit
- Added support for external connections during development

### 7. Global Error Handling
- Added global error handler in main.ts
- Better error reporting for debugging purposes

## Getting Started

### Prerequisites
- Node.js 16+ 
- npm or yarn package manager

### Installation

1. Install dependencies:
```bash
npm install
```

2. Start the development server:
```bash
npm run dev
```

3. The application will be available at `http://localhost:3000`

## Project Structure

```
src/
├── components/
│   └── AppLayout.vue           # Main application layout
├── views/
│   ├── Dashboard.vue           # Home/dashboard view
│   ├── NewTraining.vue         # Form for creating new training runs
│   ├── TrainingMonitor.vue     # Real-time training monitoring
│   ├── RunHistory.vue          # History of all training runs
│   └── RunDetails.vue          # Detailed results of a specific run
├── stores/
│   └── trainingStore.ts        # Centralized application state
├── router/
│   └── index.ts                # Application routing
├── App.vue                     # Root component
└── main.ts                     # Application entry point
```

## Backend Integration

This frontend expects a backend server running at `http://localhost:5000` with the following API endpoints:

- `/api/validate-dataset` - Validates dataset YAML configuration
- `/api/training/start` - Starts a new training run
- `/api/training/status` - Gets the status of the current training run
- `/api/training/:runId/metrics` - Gets metrics for a specific run
- `/api/runs/history` - Gets the history of all training runs
- `/api/analysis/:runId` - Gets AI analysis for a specific run
- `/api/training/:runId/download` - Downloads artifacts for a run

WebSocket events are expected at `ws://localhost:5000` for real-time updates:
- `epoch_update` - Updates with new epoch metrics
- `status_update` - Updates with training status changes
- `training_complete` - Notification of training completion
- `training_error` - Notification of training errors

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Commit your changes (`git commit -m 'Add amazing feature'`)
5. Push to the branch (`git push origin feature/amazing-feature`)
6. Open a Pull Request