FROM python:3.10-slim


ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /appdir

RUN apt-get update && apt-get install -y \
    build-essential \
    swig \
    libopenblas-dev \
    cmake \
    && rm -rf /var/lib/apt/lists/*


COPY requirements.txt .
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000


CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app.app:app"]
