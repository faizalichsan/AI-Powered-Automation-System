# Use Python base image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    imagemagick \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p media/output media/thumbnails media/audio media/temp logs database

# Expose port
EXPOSE 5000

# Set environment variables
ENV FLASK_APP=dashboard/app.py
ENV PYTHONUNBUFFERED=1

# Run application
CMD ["python", "dashboard/app.py"]
