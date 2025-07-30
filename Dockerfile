FROM python:3.10-slim


ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /appdir

# Install system dependencies needed to build and run faiss-cpu and others
RUN apt-get update && apt-get install -y \
    build-essential \
    swig \
    libopenblas-dev \
    cmake \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Copy your app code
COPY . .

# Expose the port your app runs on
EXPOSE 5000

# Start your app with gunicorn (update "app.main:app" if your entrypoint differs)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app.main:app"]
