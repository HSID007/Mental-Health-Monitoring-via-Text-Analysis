# Use an official lightweight Python runtime as a parent image
FROM python:3.10-slim

# Prevent Python from writing pyc files to disk and buffering stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory in the container
WORKDIR /app

# Install system dependencies needed for compiling certain libraries (like numpy/shap if compiled)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy the requirements file into the container
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Create outputs and models folders to prevent run-time file creation permission errors
RUN mkdir -p outputs models dataset checkpoints

# Expose ports: 8501 for Streamlit, 8000 for FastAPI
EXPOSE 8501
EXPOSE 8000

# Set healthcheck for the container
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8501/_stcore/health || exit 1

# By default, run Streamlit dashboard. Can be overridden in docker run commands to launch FastAPI
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
