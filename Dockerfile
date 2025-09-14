FROM python:3.11-slim

WORKDIR /app

# Install sistem library untuk OpenCV + build tools
RUN apt-get update && apt-get install -y \
    libgl1 libglib2.0-0 libsm6 libxrender1 libxext6 \
    build-essential \
 && rm -rf /var/lib/apt/lists/*

# Copy dan install Python dependencies
COPY requirement.txt .
RUN python -m pip install --upgrade pip wheel setuptools \
    && python -m pip install --no-cache-dir -r requirement.txt

# Copy source code
COPY . .

ENV PYTHONUNBUFFERED=1
ENV CUDA_VISIBLE_DEVICES=-1

EXPOSE 5000

CMD ["python", "src/server.py"]
