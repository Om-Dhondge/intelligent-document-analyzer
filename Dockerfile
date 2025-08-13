# Adobe Hackathon Round 1B - Intelligent Document Analyzer
# Optimized Docker container for CPU-only operation

FROM --platform=linux/amd64 python:3.12-slim

# Set working directory
WORKDIR /app

# Install system dependencies required for PyMuPDF and other packages
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better Docker layer caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY intelligent_document_analyzer.py .

# Create necessary directories
RUN mkdir -p /app/input /app/output /app/cache

# Copy the batch processing script
COPY process_all_pdfs.py .

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app
ENV DOCKER_CONTAINER=1

# Default command to process all PDFs
CMD ["python", "process_all_pdfs.py"]
