"""
YOLO Training Model - Flask Backend
Production-ready web application for YOLO model training using Ultralytics API
"""

import os
import sys
import json
import threading
import zipfile
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import psycopg2
from psycopg2.extras import RealDictCursor
from ultralytics import YOLO
import yaml
import shutil

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'yolo-training-secret-key'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'user': 'postgres',
    'password': 'postgres',
    'database': 'yolo_training'
}

# Global variables for training management
training_lock = threading.Lock()
current_training_job = None
training_thread = None

# Available models
AVAILABLE_MODELS = ['yolov8n', 'yolov8s', 'yolov8m', 'yolov8l', 'yolov8x']


def get_db_connection():
    """Create database connection"""
    return psycopg2.connect(**DB_CONFIG)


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


def create_run_in_db(project_name, run_name, model_type, dataset_yaml, image_size, rectangular):
    """Create new training run in database"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            INSERT INTO training_runs 
            (project_name, run_name, model_type, dataset_yaml, image_size, rectangular, status)
            VALUES (%s, %s, %s, %s, %s, %s, 'pending')
            RETURNING id
        """, (project_name, run_name, model_type, dataset_yaml, image_size, rectangular))
        
        run_id = cur.fetchone()[0]
        conn.commit()
        return run_id
    finally:
        cur.close()
        conn.close()


def save_config_to_db(run_id, config):
    """Save training configuration to database"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            INSERT INTO training_configs 
            (run_id, epochs, batch_size, optimizer, lr0, lrf, weight_decay, patience)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            run_id,
            config.get('epochs'),
            config.get('batch'),
            config.get('optimizer'),
            config.get('lr0'),
            config.get('lrf'),
            config.get('weight_decay'),
            config.get('patience')
        ))
        conn.commit()
    finally:
        cur.close()
        conn.close()


def save_epoch_metrics(run_id, epoch, metrics):
    """Save epoch metrics to database"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            INSERT INTO epoch_metrics 
            (run_id, epoch, train_loss, val_loss, map50, map50_95, precision, recall)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            run_id,
            epoch,
            metrics.get('train_loss'),
            metrics.get('val_loss'),
            metrics.get('map50'),
            metrics.get('map50_95'),
            metrics.get('precision'),
            metrics.get('recall')
        ))
        conn.commit()
    finally:
        cur.close()
        conn.close()


def save_final_results(run_id, results, best_epoch, total_epochs, training_time, model_path):
    """Save final results to database"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            INSERT INTO final_results 
            (run_id, final_map50, final_map50_95, final_precision, final_recall,
             best_epoch, best_map50, total_epochs, training_time_seconds, model_path)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            run_id,
            results.get('map50'),
            results.get('map50_95'),
            results.get('precision'),
            results.get('recall'),
            best_epoch,
            results.get('best_map50'),
            total_epochs,
            training_time,
            model_path
        ))
        conn.commit()
    finally:
        cur.close()
        conn.close()


def update_run_status(run_id, status, error_message=None):
    """Update training run status"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        if status == 'completed':
            cur.execute("""
                UPDATE training_runs 
                SET status = %s, completed_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """, (status, run_id))
        elif status == 'failed':
            cur.execute("""
                UPDATE training_runs 
                SET status = %s, error_message = %s, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """, (status, error_message, run_id))
        else:
            cur.execute("""
                UPDATE training_runs 
                SET status = %s, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """, (status, run_id))
        
        conn.commit()
    finally:
        cur.close()
        conn.close()


class TrainingCallback:
    """Custom callback for Ultralytics training"""
    
    def __init__(self, run_id, socketio):
        self.run_id = run_id
        self.socketio = socketio
        self.best_metrics = {'map50': 0, 'epoch': 0}
        self.epoch_data = []
    
    def on_epoch_end(self, trainer):
        """Called at the end of each epoch"""
        metrics = {
            'epoch': trainer.epoch + 1,
            'train_loss': float(trainer.loss.item()),
            'val_loss': float(trainer.validator.loss.item()) if hasattr(trainer, 'validator') else 0,
            'map50': float(trainer.metrics['metrics/map50']),
            'map50_95': float(trainer.metrics['metrics/map50-95']),
            'precision': float(trainer.metrics['metrics/precision']),
            'recall': float(trainer.metrics['metrics/recall']),
            'status': 'training'
        }
        
        # Track best epoch
        if metrics['map50'] > self.best_metrics['map50']:
            self.best_metrics['map50'] = metrics['map50']
            self.best_metrics['epoch'] = metrics['epoch']
        
        # Save to database
        save_epoch_metrics(self.run_id, metrics['epoch'], metrics)
        
        # Emit via WebSocket
        self.socketio.emit('epoch_update', metrics, room=str(self.run_id))
        
        self.epoch_data.append(metrics)
    
    def on_train_end(self, trainer):
        """Called when training completes"""
        pass


def run_training_task(run_id, config, dataset_yaml, socketio):
    """Execute training in background thread"""
    global current_training_job
    
    try:
        update_run_status(run_id, 'running')
        socketio.emit('status_update', {'status': 'running', 'message': 'Training started'}, room=str(run_id))
        
        # Create temporary YAML file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        temp_yaml_path = f'/tmp/dataset_{timestamp}.yaml'
        
        with open(temp_yaml_path, 'w') as f:
            f.write(dataset_yaml)
        
        # Initialize model
        model = YOLO(config['model'])
        callback = TrainingCallback(run_id, socketio)
        
        # Prepare training arguments
        train_args = {
            'data': temp_yaml_path,
            'imgsz': config['imgsz'],
            'rect': config.get('rect', False),
            'project': config['project'],
            'name': config['name'],
            'verbose': True
        }
        
        # Add optional hyperparameters
        optional_params = ['epochs', 'batch', 'optimizer', 'lr0', 'lrf', 'weight_decay', 'patience']
        for param in optional_params:
            if param in config and config[param] is not None:
                train_args[param] = config[param]
        
        # Start training
        start_time = datetime.now()
        results = model.train(**train_args)
        end_time = datetime.now()
        training_time = int((end_time - start_time).total_seconds())
        
        # Get final metrics
        final_metrics = {
            'map50': float(results.results_dict.get('metrics/mAP50(B)', 0)),
            'map50_95': float(results.results_dict.get('metrics/mAP50-95(B)', 0)),
            'precision': float(results.results_dict.get('metrics/precision(B)', 0)),
            'recall': float(results.results_dict.get('metrics/recall(B)', 0)),
            'best_map50': callback.best_metrics['map50']
        }
        
        # Determine model path
        run_folder = Path(config['project']) / config['name']
        model_path = str(run_folder / 'weights' / 'best.pt')
        
        # Save final results
        save_final_results(
            run_id,
            final_metrics,
            callback.best_metrics['epoch'],
            config.get('epochs', 100),
            training_time,
            model_path
        )
        
        # Update run status
        update_run_status(run_id, 'completed')
        
        # Emit completion
        socketio.emit('training_complete', {
            'status': 'completed',
            'message': 'Training completed successfully',
            'final_metrics': final_metrics,
            'best_epoch': callback.best_metrics['epoch'],
            'run_folder': str(run_folder)
        }, room=str(run_id))
        
        # Cleanup temp file
        if os.path.exists(temp_yaml_path):
            os.remove(temp_yaml_path)
            
    except Exception as e:
        error_msg = str(e)
        update_run_status(run_id, 'failed', error_msg)
        socketio.emit('training_error', {
            'status': 'failed',
            'error': error_msg
        }, room=str(run_id))
        
    finally:
        with training_lock:
            current_training_job = None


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
        return jsonify({'valid': True, 'data': result})
    else:
        return jsonify({'valid': False, 'error': result}), 400


@app.route('/api/training/start', methods=['POST'])
def start_training():
    """Start new training job"""
    global current_training_job, training_thread
    
    with training_lock:
        if current_training_job is not None:
            return jsonify({
                'success': False,
                'error': 'A training job is already running. Only one job allowed at a time.'
            }), 409
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['project', 'name', 'model', 'imgsz', 'dataset_yaml']
        missing = [f for f in required_fields if f not in data]
        
        if missing:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {", ".join(missing)}'
            }), 400
        
        # Validate dataset YAML
        is_valid, yaml_result = validate_yaml_content(data['dataset_yaml'])
        if not is_valid:
            return jsonify({'success': False, 'error': yaml_result}), 400
        
        # Validate model
        if data['model'] not in AVAILABLE_MODELS:
            return jsonify({
                'success': False,
                'error': f'Invalid model. Choose from: {", ".join(AVAILABLE_MODELS)}'
            }), 400
        
        # Auto-generate run name if empty
        if not data['name'] or data['name'].strip() == '':
            data['name'] = f"train_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}"
        
        # Validate project name
        if not data['project'] or data['project'].strip() == '':
            return jsonify({'success': False, 'error': 'Project name cannot be empty'}), 400
        
        # Create run in database
        try:
            run_id = create_run_in_db(
                project_name=data['project'],
                run_name=data['name'],
                model_type=data['model'],
                dataset_yaml=data['dataset_yaml'],
                image_size=data['imgsz'],
                rectangular=data.get('rect', False)
            )
            
            # Save configuration
            save_config_to_db(run_id, data)
            
            # Start training in background thread
            training_thread = threading.Thread(
                target=run_training_task,
                args=(run_id, data, data['dataset_yaml'], socketio),
                daemon=True
            )
            training_thread.start()
            current_training_job = run_id
            
            return jsonify({
                'success': True,
                'run_id': run_id,
                'message': 'Training started successfully'
            })
            
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'Database error: {str(e)}'
            }), 500


@app.route('/api/training/status', methods=['GET'])
def get_training_status():
    """Get current training status"""
    with training_lock:
        if current_training_job is None:
            return jsonify({'active': False})
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        try:
            cur.execute("""
                SELECT * FROM training_runs WHERE id = %s
            """, (current_training_job,))
            
            run = cur.fetchone()
            
            if run:
                return jsonify({
                    'active': True,
                    'run_id': run['id'],
                    'status': run['status'],
                    'project_name': run['project_name'],
                    'run_name': run['run_name'],
                    'model_type': run['model_type'],
                    'created_at': run['created_at'].isoformat()
                })
            else:
                return jsonify({'active': False})
        finally:
            cur.close()
            conn.close()


@app.route('/api/training/<int:run_id>/metrics', methods=['GET'])
def get_run_metrics(run_id):
    """Get metrics for a specific run"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        # Get epoch metrics
        cur.execute("""
            SELECT * FROM epoch_metrics WHERE run_id = %s ORDER BY epoch
        """, (run_id,))
        
        epoch_metrics = cur.fetchall()
        
        # Get final results
        cur.execute("""
            SELECT * FROM final_results WHERE run_id = %s
        """, (run_id,))
        
        final_results = cur.fetchone()
        
        # Get run info
        cur.execute("""
            SELECT * FROM training_runs WHERE id = %s
        """, (run_id,))
        
        run_info = cur.fetchone()
        
        return jsonify({
            'run_info': run_info,
            'epoch_metrics': epoch_metrics,
            'final_results': final_results
        })
    finally:
        cur.close()
        conn.close()


@app.route('/api/runs/history', methods=['GET'])
def get_runs_history():
    """Get training runs history"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        cur.execute("SELECT * FROM run_history_view")
        runs = cur.fetchall()
        
        return jsonify({'runs': runs})
    finally:
        cur.close()
        conn.close()


@app.route('/api/training/<int:run_id>/download', methods=['GET'])
def download_run_artifacts(run_id):
    """Download training artifacts as ZIP"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        cur.execute("""
            SELECT project_name, run_name FROM training_runs WHERE id = %s
        """, (run_id,))
        
        run = cur.fetchone()
        
        if not run:
            return jsonify({'error': 'Run not found'}), 404
        
        run_folder = Path(run['project_name']) / run['run_name']
        
        if not run_folder.exists():
            return jsonify({'error': 'Run folder not found'}), 404
        
        # Create ZIP file
        zip_path = f'/tmp/{run["project_name"]}_{run["run_name"]}_artifacts.zip'
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Add weights
            weights_folder = run_folder / 'weights'
            if weights_folder.exists():
                for pt_file in weights_folder.glob('*.pt'):
                    zipf.write(pt_file, arcname=f'weights/{pt_file.name}')
            
            # Add results.csv
            results_csv = run_folder / 'results.csv'
            if results_csv.exists():
                zipf.write(results_csv, arcname='results.csv')
            
            # Add plots folder
            plots_folder = run_folder / 'plots'
            if plots_folder.exists():
                for plot_file in plots_folder.glob('*'):
                    zipf.write(plot_file, arcname=f'plots/{plot_file.name}')
            
            # Add args.yaml
            args_yaml = run_folder / 'args.yaml'
            if args_yaml.exists():
                zipf.write(args_yaml, arcname='args.yaml')
        
        return send_file(
            zip_path,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f'{run["project_name"]}_{run["run_name"]}_artifacts.zip'
        )
        
    finally:
        cur.close()
        conn.close()


@app.route('/api/analysis/<int:run_id>', methods=['GET'])
def analyze_training(run_id):
    """Analyze training results and provide recommendations"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        # Get all epoch metrics
        cur.execute("""
            SELECT * FROM epoch_metrics WHERE run_id = %s ORDER BY epoch
        """, (run_id,))
        
        metrics = cur.fetchall()
        
        if not metrics:
            return jsonify({'error': 'No metrics found'}), 404
        
        analysis = {
            'issues': [],
            'recommendations': []
        }
        
        # Analyze overfitting
        if len(metrics) > 10:
            recent_val_loss = [m['val_loss'] for m in metrics[-5:]]
            recent_train_loss = [m['train_loss'] for m in metrics[-5:]]
            
            if all(recent_val_loss[i] > recent_val_loss[i+1] for i in range(len(recent_val_loss)-1)) and \
               all(recent_train_loss[i] < recent_train_loss[i+1] for i in range(len(recent_train_loss)-1)):
                analysis['issues'].append('Overfitting detected')
                analysis['recommendations'].append('Consider reducing epochs or increasing data augmentation')
        
        # Analyze underfitting
        avg_train_loss = sum(m['train_loss'] for m in metrics[-5:]) / 5
        if avg_train_loss > 2.0:
            analysis['issues'].append('Possible underfitting')
            analysis['recommendations'].append('Consider increasing epochs or using a larger model')
        
        # Analyze recall
        final_metric = metrics[-1]
        if final_metric['map50'] > 0.6 and final_metric['recall'] < 0.5:
            analysis['issues'].append('Low recall despite good mAP')
            analysis['recommendations'].append('Consider adjusting confidence threshold or NMS settings')
        
        # Low performance
        if final_metric['map50'] < 0.5:
            analysis['issues'].append('Low overall performance')
            analysis['recommendations'].append('Consider increasing epochs, tuning learning rate, or checking dataset quality')
        
        return jsonify({
            'run_id': run_id,
            'analysis': analysis,
            'final_metrics': {
                'map50': final_metric['map50'],
                'map50_95': final_metric['map50_95'],
                'precision': final_metric['precision'],
                'recall': final_metric['recall']
            }
        })
        
    finally:
        cur.close()
        conn.close()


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
