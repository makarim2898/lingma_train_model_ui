"""
YOLO Training Studio - Simplified Backend (No ML dependencies)
For testing frontend-backend integration
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import yaml
import threading
import time
from datetime import datetime

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'yolo-training-secret-key'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Mock database
training_runs = []
current_run_id = 0
training_active = False

# Available models
AVAILABLE_MODELS = ['yolov8n', 'yolov8s', 'yolov8m', 'yolov8l', 'yolov8x']


def validate_yaml_content(yaml_content):
    """Validate data.yaml content"""
    try:
        data = yaml.safe_load(yaml_content)
        required_fields = ['train', 'val', 'nc', 'names']
        
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return False, f"Missing required fields: {', '.join(missing_fields)}"
        
        if not isinstance(data['nc'], int) or data['nc'] <= 0:
            return False, "Field 'nc' must be a positive integer"
        
        if not isinstance(data['names'], list) or len(data['names']) != data['nc']:
            return False, "Field 'names' must be a list with length equal to 'nc'"
        
        return True, data
    except yaml.YAMLError as e:
        return False, f"Invalid YAML format: {str(e)}"


def mock_training_simulation(run_id, config, socketio):
    """Simulate training for testing"""
    global training_active
    
    try:
        # Simulate epochs
        epochs = config.get('epochs', 10)
        
        for epoch in range(1, epochs + 1):
            if not training_active:
                break
                
            # Generate mock metrics
            metrics = {
                'epoch': epoch,
                'train_loss': round(2.5 - (epoch * 0.15) + (epoch * 0.01), 4),
                'val_loss': round(2.6 - (epoch * 0.14) + (epoch * 0.015), 4),
                'map50': round(0.3 + (epoch * 0.04), 4),
                'map50_95': round(0.2 + (epoch * 0.03), 4),
                'precision': round(0.4 + (epoch * 0.035), 4),
                'recall': round(0.35 + (epoch * 0.03), 4),
                'status': 'training'
            }
            
            socketio.emit('epoch_update', metrics, room=str(run_id))
            time.sleep(1)  # Simulate 1 second per epoch
        
        # Training complete
        socketio.emit('training_complete', {
            'status': 'completed',
            'message': 'Training completed successfully',
            'final_metrics': {
                'map50': 0.72,
                'map50_95': 0.54,
                'precision': 0.78,
                'recall': 0.69
            }
        }, room=str(run_id))
        
    except Exception as e:
        socketio.emit('training_error', {
            'status': 'failed',
            'error': str(e)
        }, room=str(run_id))
    finally:
        training_active = False


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})


@app.route('/api/models', methods=['GET'])
def get_available_models():
    """Get available YOLO models"""
    return jsonify({'models': AVAILABLE_MODELS})


@app.route('/api/validate-dataset', methods=['POST'])
def validate_dataset():
    """Validate dataset YAML content"""
    data = request.get_json()
    
    if not data or 'yaml_content' not in data:
        return jsonify({'valid': False, 'error': 'No YAML content provided'}), 400
    
    is_valid, result = validate_yaml_content(data['yaml_content'])
    
    if is_valid:
        return jsonify({'valid': True})
    else:
        return jsonify({'valid': False, 'error': result}), 400


@app.route('/api/training/start', methods=['POST'])
def start_training():
    """Start new training job"""
    global current_run_id, training_active
    
    if training_active:
        return jsonify({
            'success': False,
            'error': 'A training job is already running.'
        }), 409
    
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['project', 'model', 'imgsz', 'dataset_yaml']
    missing = [f for f in required_fields if f not in data]
    
    if missing:
        return jsonify({
            'success': False,
            'error': f'Missing required fields: {", ".join(missing)}'
        }), 400
    
    # Validate dataset YAML
    is_valid, _ = validate_yaml_content(data['dataset_yaml'])
    if not is_valid:
        return jsonify({'success': False, 'error': 'Invalid dataset YAML'}), 400
    
    # Create run
    current_run_id += 1
    run_id = current_run_id
    
    run_data = {
        'id': run_id,
        'project': data['project'],
        'model': data['model'],
        'status': 'running'
    }
    training_runs.append(run_data)
    training_active = True
    
    # Start mock training in background
    thread = threading.Thread(target=mock_training_simulation, args=(run_id, data, socketio))
    thread.start()
    
    return jsonify({
        'success': True,
        'run_id': run_id,
        'message': 'Training started successfully'
    })


@app.route('/api/training/status', methods=['GET'])
def get_training_status():
    """Get current training status"""
    return jsonify({
        'active': training_active,
        'run_id': current_run_id if training_active else None
    })


@app.route('/api/training/<int:run_id>/metrics', methods=['GET'])
def get_run_metrics(run_id):
    """Get metrics for a specific run (mock)"""
    return jsonify({
        'run_info': {'id': run_id, 'status': 'running' if training_active else 'completed'},
        'epoch_metrics': [],
        'final_results': None
    })


@app.route('/api/runs/history', methods=['GET'])
def get_runs_history():
    """Get training runs history"""
    return jsonify({'runs': training_runs})


@socketio.on('connect')
def handle_connect():
    """Handle WebSocket connection"""
    print('Client connected')


@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection"""
    print('Client disconnected')


@socketio.on('join_room')
def handle_join_room(data):
    """Join a training run room for real-time updates"""
    run_id = data.get('run_id')
    if run_id:
        from flask_socketio import join_room
        join_room(str(run_id))
        emit('joined', {'room': str(run_id)})


if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)
