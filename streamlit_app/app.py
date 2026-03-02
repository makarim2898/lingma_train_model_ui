"""
YOLO Training Studio - Streamlit Frontend
A simple, elegant interface for training YOLO models
"""

import streamlit as st
import requests
import socketio
import yaml
import time
from datetime import datetime
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path

# Configuration
API_BASE = "http://localhost:5000"
SOCKET_URL = "http://localhost:5000"

# Page config
st.set_page_config(
    page_title="YOLO Training Studio",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }
    .stButton>button {
        width: 100%;
        background-color: #FF4B4B;
        color: white;
        font-weight: bold;
    }
    .metric-card {
        background-color: #1E1E1E;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .success-box {
        background-color: #28a745;
        padding: 15px;
        border-radius: 5px;
        color: white;
    }
    .error-box {
        background-color: #dc3545;
        padding: 15px;
        border-radius: 5px;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'training_active' not in st.session_state:
    st.session_state.training_active = False
if 'current_run_id' not in st.session_state:
    st.session_state.current_run_id = None
if 'epoch_data' not in st.session_state:
    st.session_state.epoch_data = []

# Sidebar
with st.sidebar:
    st.title("🎯 YOLO Training Studio")
    st.markdown("---")
    
    menu = st.radio(
        "Navigation",
        ["Dashboard", "New Training", "Training Monitor", "History"],
        index=0
    )
    
    st.markdown("---")
    
    # Check backend status
    try:
        health = requests.get(f"{API_BASE}/api/health", timeout=2)
        if health.status_code == 200:
            st.success("✅ Backend Connected")
        else:
            st.error("❌ Backend Error")
    except:
        st.error("❌ Backend Offline")
        st.info("Start backend: `python backend/app.py`")

# Dashboard Page
if menu == "Dashboard":
    st.title("🎯 YOLO Training Studio")
    st.subheader("Train YOLO models with real-time monitoring")
    
    # Stats row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Active Training", "Yes" if st.session_state.training_active else "No")
    
    # Get history stats
    try:
        history_resp = requests.get(f"{API_BASE}/api/runs/history", timeout=2)
        if history_resp.status_code == 200:
            runs = history_resp.json().get('runs', [])
            completed = len([r for r in runs if r.get('status') == 'completed'])
            
            with col2:
                st.metric("Completed Runs", completed)
            
            if completed > 0:
                avg_map = sum(float(r.get('final_map50', 0)) for r in runs if r.get('final_map50')) / completed
                with col3:
                    st.metric("Avg mAP50", f"{avg_map:.3f}")
            else:
                with col3:
                    st.metric("Avg mAP50", "N/A")
        else:
            with col2:
                st.metric("Completed Runs", "N/A")
            with col3:
                st.metric("Avg mAP50", "N/A")
    except:
        with col2:
            st.metric("Completed Runs", "N/A")
        with col3:
            st.metric("Avg mAP50", "N/A")
    
    with col4:
        st.metric("Models Available", "5")
    
    st.markdown("---")
    
    # Quick actions
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🚀 Quick Start")
        st.write("Start training a new YOLO model in minutes")
        if st.button("New Training Run", use_container_width=True, type="primary"):
            st.switch_page("pages/01_New_Training.py")
    
    with col2:
        st.subheader("📊 Recent Activity")
        try:
            history_resp = requests.get(f"{API_BASE}/api/runs/history", timeout=2)
            if history_resp.status_code == 200:
                runs = history_resp.json().get('runs', [])[:5]
                if runs:
                    for run in runs:
                        status_color = "🟢" if run.get('status') == 'completed' else "🔴"
                        st.write(f"{status_color} **{run.get('run_name')}** - {run.get('model_type')}")
                else:
                    st.info("No training runs yet")
        except:
            st.info("No data available")

# New Training Page
elif menu == "New Training":
    st.title("🆕 New Training Run")
    
    # Step 1: Dataset
    st.header("Step 1: Dataset Configuration")
    dataset_yaml = st.text_area(
        "Dataset YAML (data.yaml)",
        height=200,
        placeholder="""train: /path/to/train/images
val: /path/to/val/images
nc: 3
names: ['class1', 'class2', 'class3']"""
    )
    
    col1, col2 = st.columns(2)
    with col1:
        validate_btn = st.button("Validate Dataset", use_container_width=True)
    
    if validate_btn and dataset_yaml:
        try:
            data = yaml.safe_load(dataset_yaml)
            required = ['train', 'val', 'nc', 'names']
            missing = [f for f in required if f not in data]
            
            if missing:
                st.error(f"Missing fields: {missing}")
            else:
                st.success(f"✅ Valid! Classes: {data['names']}")
                st.session_state.dataset_valid = True
                st.session_state.dataset_info = data
        except Exception as e:
            st.error(f"Invalid YAML: {e}")
    
    st.markdown("---")
    
    # Step 2: Required Parameters
    st.header("Step 2: Required Parameters")
    
    col1, col2 = st.columns(2)
    
    with col1:
        project_name = st.text_input("Project Name *", placeholder="my-project")
        model_type = st.selectbox(
            "Model Architecture *",
            ["yolov8n", "yolov8s", "yolov8m", "yolov8l", "yolov8x"],
            help="yolov8n: Fastest, yolov8x: Most accurate"
        )
    
    with col2:
        run_name = st.text_input("Run Name (optional)", placeholder="train_001")
        image_size = st.number_input("Image Size *", value=640, min_value=320, max_value=1280, step=32)
    
    rect_training = st.checkbox("Use rectangular training", value=False)
    
    st.markdown("---")
    
    # Step 3: Optional Hyperparameters
    st.header("Step 3: Optional Hyperparameters")
    st.caption("Leave empty to use Ultralytics defaults")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        epochs = st.number_input("Epochs", value=100, min_value=1)
        batch_size = st.number_input("Batch Size", value=16, min_value=1)
    
    with col2:
        optimizer = st.selectbox("Optimizer", ["", "SGD", "Adam", "AdamW"])
        lr0 = st.number_input("Initial LR (lr0)", value=0.01, format="%.4f")
    
    with col3:
        lrf = st.number_input("Final LR (lrf)", value=0.01, format="%.4f")
        weight_decay = st.number_input("Weight Decay", value=0.0005, format="%.6f")
        patience = st.number_input("Patience", value=100, min_value=1)
    
    st.markdown("---")
    
    # Start Training Button
    start_col = st.columns([3, 1])
    with start_col[0]:
        start_btn = st.button(
            "🚀 Start Training", 
            type="primary",
            use_container_width=True,
            disabled=st.session_state.training_active
        )
    
    if start_btn:
        # Validate inputs
        errors = []
        if not project_name.strip():
            errors.append("Project name is required")
        if not dataset_yaml.strip():
            errors.append("Dataset YAML is required")
        
        if errors:
            for err in errors:
                st.error(err)
        else:
            # Prepare config
            config = {
                "project": project_name.strip(),
                "name": run_name.strip() if run_name.strip() else f"train_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}",
                "model": model_type,
                "imgsz": image_size,
                "rect": rect_training,
                "dataset_yaml": dataset_yaml,
                "epochs": epochs if epochs else None,
                "batch": batch_size if batch_size else None,
                "optimizer": optimizer if optimizer else None,
                "lr0": lr0 if lr0 else None,
                "lrf": lrf if lrf else None,
                "weight_decay": weight_decay if weight_decay else None,
                "patience": patience if patience else None
            }
            
            # Remove None values
            config = {k: v for k, v in config.items() if v is not None}
            
            try:
                with st.spinner("Starting training..."):
                    resp = requests.post(f"{API_BASE}/api/training/start", json=config, timeout=10)
                    
                    if resp.status_code == 200 and resp.json().get('success'):
                        run_id = resp.json()['run_id']
                        st.session_state.training_active = True
                        st.session_state.current_run_id = run_id
                        st.session_state.epoch_data = []
                        st.success(f"✅ Training started! Run ID: {run_id}")
                        time.sleep(1)
                        st.switch_page("pages/02_Training_Monitor.py")
                    else:
                        error = resp.json().get('error', 'Unknown error')
                        st.error(f"❌ Failed to start: {error}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

# Training Monitor Page
elif menu == "Training Monitor":
    st.title("📊 Training Monitor")
    
    if not st.session_state.training_active:
        st.info("No active training. Start a new training run from the 'New Training' page.")
        if st.button("Go to New Training"):
            st.switch_page("pages/01_New_Training.py")
    else:
        run_id = st.session_state.current_run_id
        
        # Status
        try:
            status_resp = requests.get(f"{API_BASE}/api/training/status", timeout=2)
            if status_resp.status_code == 200:
                status = status_resp.json()
                if status.get('active'):
                    st.success(f"🟢 Training Active - Run #{run_id}")
                else:
                    st.session_state.training_active = False
                    st.warning("Training completed or stopped")
        except:
            pass
        
        # Load metrics
        try:
            metrics_resp = requests.get(f"{API_BASE}/api/training/{run_id}/metrics", timeout=2)
            if metrics_resp.status_code == 200:
                data = metrics_resp.json()
                
                if data.get('epoch_metrics'):
                    epoch_data = data['epoch_metrics']
                    df = pd.DataFrame(epoch_data)
                    
                    # Metrics row
                    if not df.empty:
                        latest = df.iloc[-1]
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            st.metric("Current Epoch", f"{latest['epoch']}")
                        with col2:
                            st.metric("Train Loss", f"{latest['train_loss']:.4f}")
                        with col3:
                            st.metric("mAP50", f"{latest['map50']:.4f}")
                        with col4:
                            st.metric("Precision", f"{latest['precision']:.4f}")
                    
                    # Charts
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        fig_loss = go.Figure()
                        fig_loss.add_trace(go.Scatter(x=df['epoch'], y=df['train_loss'], 
                                                     mode='lines+markers', name='Train Loss'))
                        fig_loss.add_trace(go.Scatter(x=df['epoch'], y=df['val_loss'], 
                                                     mode='lines+markers', name='Val Loss'))
                        fig_loss.update_layout(title="Loss Curves", 
                                             xaxis_title="Epoch", 
                                             yaxis_title="Loss",
                                             template="plotly_dark")
                        st.plotly_chart(fig_loss, use_container_width=True)
                    
                    with col2:
                        fig_map = go.Figure()
                        fig_map.add_trace(go.Scatter(x=df['epoch'], y=df['map50'], 
                                                    mode='lines+markers', name='mAP50'))
                        fig_map.add_trace(go.Scatter(x=df['epoch'], y=df['map50_95'], 
                                                    mode='lines+markers', name='mAP50-95'))
                        fig_map.update_layout(title="mAP Progress", 
                                            xaxis_title="Epoch", 
                                            yaxis_title="mAP",
                                            template="plotly_dark")
                        st.plotly_chart(fig_map, use_container_width=True)
                    
                    # Data table
                    with st.expander("View All Epoch Data"):
                        st.dataframe(df, use_container_width=True)
                
        except Exception as e:
            st.info("Waiting for training data...")
        
        # Auto-refresh
        if st.session_state.training_active:
            time.sleep(2)
            st.rerun()

# History Page
elif menu == "History":
    st.title("📜 Training History")
    
    try:
        history_resp = requests.get(f"{API_BASE}/api/runs/history", timeout=2)
        if history_resp.status_code == 200:
            runs = history_resp.json().get('runs', [])
            
            if runs:
                # Filter
                col1, col2 = st.columns(2)
                with col1:
                    status_filter = st.selectbox("Filter by Status", ["All", "completed", "running", "failed"])
                
                filtered_runs = runs
                if status_filter != "All":
                    filtered_runs = [r for r in runs if r.get('status') == status_filter]
                
                # Display
                for run in filtered_runs:
                    with st.container():
                        col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 2, 2])
                        
                        with col1:
                            st.write(f"**{run.get('run_name')}**")
                            st.caption(f"Project: {run.get('project_name')}")
                        
                        with col2:
                            st.write(run.get('model_type'))
                        
                        with col3:
                            status_emoji = "🟢" if run.get('status') == 'completed' else "🔴"
                            st.write(f"{status_emoji} {run.get('status')}")
                        
                        with col4:
                            map50 = run.get('final_map50')
                            if map50:
                                st.write(f"mAP50: {float(map50):.3f}")
                            else:
                                st.write("-")
                        
                        with col5:
                            created = run.get('created_at', '')
                            if created:
                                st.caption(datetime.fromisoformat(created).strftime('%Y-%m-%d %H:%M'))
                        
                        st.divider()
            else:
                st.info("No training runs found")
    except Exception as e:
        st.error(f"Failed to load history: {e}")
