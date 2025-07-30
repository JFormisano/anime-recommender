FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install dependencies needed by FAISS
RUN apt-get update && apt-get install -y \
    build-essential \
    swig \
    libopenblas-dev \
    cmake \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy dependencies
COPY requirements.txt .

RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Copy entire app folder into container
COPY app/ .

# Expose port
EXPOSE 5000

# Run app using gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app.app:app"]
