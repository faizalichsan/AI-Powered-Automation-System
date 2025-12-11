#!/bin/bash

echo "🚀 Starting YouTube Shorts Auto Bot..."

# Initialize database
echo "📊 Initializing database..."
python -c "from database.db import get_db; get_db()"

# Start scheduler in background
echo "⏰ Starting scheduler..."
python bot/scheduler.py &

# Start Flask dashboard
echo "🌐 Starting dashboard on port ${PORT:-5000}..."
python dashboard/app.py
