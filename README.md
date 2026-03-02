# YOLO Training Studio

A production-ready web application for training YOLO models using the Ultralytics Python API. Features real-time monitoring, automated analysis, and an intuitive Vue.js 3 interface.

## Features

- 🎯 **Simple Dataset Configuration** - Paste your data.yaml content directly
- 🔥 **Real-time Training Monitoring** - Live WebSocket updates for each epoch
- 📊 **Interactive Charts** - Loss curves, mAP progress, and performance metrics
- 🤖 **Automated Analysis** - Rule-based heuristics detect overfitting, underfitting, and provide recommendations
- 💾 **PostgreSQL Database** - Persistent storage for run history, metrics, and configurations
- 📦 **One-Click Download** - Export trained models and artifacts as ZIP
- 🎨 **Modern Dark UI** - Beautiful Vue.js 3 + CoreUI interface

## Architecture

```
┌─────────────────────────────────────────┐
│         Vue.js 3 + CoreUI Frontend      │
│         (WebSocket + REST Client)       │
└──────────────┬──────────────────────────┘
               │
               │ WebSocket + REST API
               ▼
┌─────────────────────────────────────────┐
│           Flask Backend                 │
│    (Flask-SocketIO + Ultralytics)       │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│         PostgreSQL Database             │
│    (Runs, Metrics, Configurations)      │
└─────────────────────────────────────────┘
```

## Tech Stack

### Backend
- **Flask** 3.0+ - Python web framework
- **Flask-SocketIO** - WebSocket support for real-time updates
- **Ultralytics** 8.0+ - YOLOv8 model training
- **PostgreSQL** - Database for persistence
- **Psycopg2** - PostgreSQL adapter

### Frontend
- **Vue.js 3** - Progressive JavaScript framework
- **CoreUI** - Component library with dark mode
- **Pinia** - State management
- **Vue Router** - Navigation
- **Socket.io-client** - WebSocket client
- **Chart.js** - Data visualization
- **TypeScript** - Type safety

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Conda/Miniconda (recommended)

### Installation

#### Option 1: Automated Setup (Recommended)

**Windows:**
```bash
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

#### Option 2: Manual Setup

1. **Create Conda Environment**
```bash
conda create -n yolo_training python=3.10 -y
conda activate yolo_training
```

2. **Install Backend Dependencies**
```bash
cd backend
pip install -r requirements.txt
```

3. **Setup Database**
```bash
# Create database
psql -U postgres -c "CREATE DATABASE yolo_training;"

# Apply schema
psql -U postgres -d yolo_training -f database/schema.sql
```

4. **Install Frontend Dependencies**
```bash
cd frontend
npm install
```

## Configuration

### Database Credentials

Update in `backend/app.py` if needed:

```python
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'user': 'postgres',
    'password': 'postgres',
    'database': 'yolo_training'
}
```

### Dataset Configuration

Your `data.yaml` must include:

```yaml
train: /path/to/train/images
val: /path/to/val/images
nc: 3
names: ['class1', 'class2', 'class3']
```

## Running the Application

### Terminal 1 - Backend
```bash
cd backend
conda activate yolo_training
python app.py
```

Backend will start on `http://localhost:5000`

### Terminal 2 - Frontend
```bash
cd frontend
npm run dev
```

Frontend will start on `http://localhost:3000`

## Usage Flow

1. **Dashboard** - View overview and recent activity
2. **New Training** - Configure your training run:
   - Paste dataset YAML
   - Select model (yolov8n/yolov8s/yolov8m/yolov8l/yolov8x)
   - Set required parameters (image size, project name)
   - Optional hyperparameters (epochs, batch size, learning rate, etc.)
3. **Live Monitoring** - Watch training progress in real-time:
   - Epoch-by-epoch metrics
   - Loss curves and mAP charts
   - WebSocket updates
4. **Results** - Analyze completed training:
   - Final metrics panel
   - AI-powered analysis and recommendations
   - Download artifacts (weights, plots, results)

## API Endpoints

### REST API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/models` | GET | Available YOLO models |
| `/api/validate-dataset` | POST | Validate dataset YAML |
| `/api/training/start` | POST | Start new training |
| `/api/training/status` | GET | Get current training status |
| `/api/training/<id>/metrics` | GET | Get run metrics |
| `/api/runs/history` | GET | Get all training runs |
| `/api/training/<id>/download` | GET | Download artifacts ZIP |
| `/api/analysis/<id>` | GET | Get AI analysis |

### WebSocket Events

| Event | Direction | Description |
|-------|-----------|-------------|
| `connect` | Client → Server | WebSocket connection |
| `join_room` | Client → Server | Join training room |
| `epoch_update` | Server → Client | New epoch metrics |
| `status_update` | Server → Client | Training status change |
| `training_complete` | Server → Client | Training finished |
| `training_error` | Server → Client | Training failed |

## Database Schema

### Tables

- **training_runs** - Main training run metadata
- **training_configs** - Hyperparameter configurations
- **epoch_metrics** - Per-epoch metrics (loss, mAP, etc.)
- **final_results** - Aggregated final results

## Model Options

| Model | Size | Speed | Accuracy | Use Case |
|-------|------|-------|----------|----------|
| yolov8n | Nano | Fastest | Lower | Edge devices, real-time |
| yolov8s | Small | Fast | Good | Balanced performance |
| yolov8m | Medium | Medium | Better | General purpose |
| yolov8l | Large | Slow | High | High accuracy needs |
| yolov8x | XLarge | Slowest | Highest | Maximum accuracy |

## Automated Analysis Rules

The system automatically detects:

1. **Overfitting** - Validation loss increases while training loss decreases
   - Suggestion: Reduce epochs or increase augmentation

2. **Underfitting** - Both losses remain high
   - Suggestion: Increase epochs or use larger model

3. **Low Recall** - High mAP but low recall
   - Suggestion: Adjust confidence threshold or NMS

4. **Low Performance** - mAP50 < 0.5
   - Suggestion: Increase epochs, tune learning rate, check dataset quality

## Project Structure

```
yolo-training-studio/
├── backend/
│   ├── app.py              # Main Flask application
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/     # Vue components
│   │   ├── views/          # Page views
│   │   ├── stores/         # Pinia state management
│   │   ├── router/         # Vue Router config
│   │   ├── App.vue         # Root component
│   │   └── main.ts         # Entry point
│   ├── index.html
│   └── package.json
├── database/
│   └── schema.sql          # PostgreSQL DDL
├── setup.bat               # Windows setup script
└── setup.sh                # Linux/Mac setup script
```

## Troubleshooting

### Database Connection Error
- Ensure PostgreSQL is running
- Check credentials in `backend/app.py`
- Verify database exists: `psql -U postgres -l`

### WebSocket Not Connecting
- Check firewall settings
- Ensure backend is running on port 5000
- Verify CORS settings

### Training Fails to Start
- Validate dataset YAML format
- Check that image paths exist
- Verify GPU/CUDA availability (if using GPU)

## License

MIT License - See LICENSE file for details

## Credits

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics)
- [Vue.js](https://vuejs.org/)
- [CoreUI](https://coreui.io/)
- [Flask](https://flask.palletsprojects.com/)

---

Built with ❤️ for the computer vision community
