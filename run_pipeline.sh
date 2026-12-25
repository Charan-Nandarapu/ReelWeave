#!/bin/bash

PROJECT_DIR="$HOME/ai-reels-engine"
cd "$PROJECT_DIR" || exit 1

source "$PROJECT_DIR/.venv/bin/activate"

mkdir -p logs

flock -n "$PROJECT_DIR/pipeline.lock" \
    python -m src.workflow.process_queue \
    >> "$PROJECT_DIR/logs/scheduler.log" 2>&1
