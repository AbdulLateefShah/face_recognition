# ULTIMATE WORKING Dockerfile - Avoids dlib compilation conflict
# This version prevents face-recognition from trying to compile dlib

FROM python:3.10-slim

# Add cmake for dlib compilation as backup (but we'll avoid using it)
RUN apt-get update && apt-get install -y --no-install-recommends \
    cmake \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install packages in specific order to avoid conflicts
# Install dlib-binary first, then face-recognition without dependencies
# RUN pip install -r requirements.txt


RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir numpy==1.24.4 && \
    pip install --no-cache-dir dlib-binary==19.24.1 && \
    pip install --no-cache-dir --no-deps face-recognition==1.3.0 && \
    pip install --no-cache-dir \
    face-recognition-models==0.3.0 \
    click>=6.0 \
    opencv-python-headless==4.8.1.78 \
    psycopg2-binary==2.9.10 \
    Pillow==10.0.1

# Create non-root user
RUN useradd --create-home --shell /bin/bash appuser

# Set working directory
WORKDIR /app

# Copy application files
COPY --chown=appuser:appuser . .

# Switch to non-root user
USER appuser

# Environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Default command
CMD ["python", "app.py"]

# ========================
# Key fixes:
# - Installs cmake as backup (in case needed)
# - Installs dlib-binary first
# - Uses --no-deps for face-recognition to avoid dlib conflict
# - Manually installs face-recognition dependencies
# - Should build in 60-90 seconds
# ========================