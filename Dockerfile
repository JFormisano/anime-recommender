FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    swig \
    libopenblas-dev \
    cmake \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Copy entire app folder including all files
COPY app ./app

# Expose port
EXPOSE 5000

# Run gunicorn with module path including app folder
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app.app:app"]
