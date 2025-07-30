# Use lightweight Python image
FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set working directory in container
WORKDIR /appdir

# Install system dependencies for FAISS, NumPy, etc.
RUN apt-get update && apt-get install -y \
    build-essential \
    libopenblas-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Copy entire project (including app/ directory)
COPY . .

# Expose port (matches Flask/Gunicorn default)
EXPOSE 5000

# Start the app using Gunicorn (change 'main' to your actual filename inside /app)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app.main:app"]
