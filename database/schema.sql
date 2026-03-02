-- YOLO Training Model Database Schema
-- PostgreSQL DDL

CREATE DATABASE IF NOT EXISTS yolo_training;

\c yolo_training;

-- Training Runs Table
CREATE TABLE IF NOT EXISTS training_runs (
    id SERIAL PRIMARY KEY,
    project_name VARCHAR(255) NOT NULL,
    run_name VARCHAR(255) NOT NULL,
    model_type VARCHAR(50) NOT NULL,
    dataset_yaml TEXT NOT NULL,
    image_size INTEGER NOT NULL,
    rectangular BOOLEAN DEFAULT FALSE,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT,
    UNIQUE(project_name, run_name)
);

-- Training Configuration Table
CREATE TABLE IF NOT EXISTS training_configs (
    id SERIAL PRIMARY KEY,
    run_id INTEGER REFERENCES training_runs(id) ON DELETE CASCADE,
    epochs INTEGER,
    batch_size INTEGER,
    optimizer VARCHAR(50),
    lr0 DECIMAL(10, 8),
    lrf DECIMAL(10, 8),
    weight_decay DECIMAL(10, 8),
    patience INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Epoch Metrics Table
CREATE TABLE IF NOT EXISTS epoch_metrics (
    id SERIAL PRIMARY KEY,
    run_id INTEGER REFERENCES training_runs(id) ON DELETE CASCADE,
    epoch INTEGER NOT NULL,
    train_loss DECIMAL(10, 6),
    val_loss DECIMAL(10, 6),
    map50 DECIMAL(10, 6),
    map50_95 DECIMAL(10, 6),
    precision DECIMAL(10, 6),
    recall DECIMAL(10, 6),
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Final Results Table
CREATE TABLE IF NOT EXISTS final_results (
    id SERIAL PRIMARY KEY,
    run_id INTEGER REFERENCES training_runs(id) ON DELETE CASCADE UNIQUE,
    final_map50 DECIMAL(10, 6),
    final_map50_95 DECIMAL(10, 6),
    final_precision DECIMAL(10, 6),
    final_recall DECIMAL(10, 6),
    best_epoch INTEGER,
    best_map50 DECIMAL(10, 6),
    total_epochs INTEGER,
    training_time_seconds INTEGER,
    model_path VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for Performance
CREATE INDEX idx_runs_status ON training_runs(status);
CREATE INDEX idx_runs_project ON training_runs(project_name);
CREATE INDEX idx_metrics_run_id ON epoch_metrics(run_id);
CREATE INDEX idx_metrics_epoch ON epoch_metrics(epoch);
CREATE INDEX idx_configs_run_id ON training_configs(run_id);

-- View for Run History with Latest Metrics
CREATE OR REPLACE VIEW run_history_view AS
SELECT 
    tr.id,
    tr.project_name,
    tr.run_name,
    tr.model_type,
    tr.status,
    tr.created_at,
    tr.completed_at,
    fr.final_map50,
    fr.final_map50_95,
    fr.best_epoch,
    tc.epochs as total_epochs
FROM training_runs tr
LEFT JOIN final_results fr ON tr.id = fr.run_id
LEFT JOIN training_configs tc ON tr.id = tc.run_id
ORDER BY tr.created_at DESC;
