# Используем базовый образ с CUDA и CUDNN. 
# Это обеспечит работу PyTorch на GPU.
FROM nvidia/cuda:12.1.1-cudnn8-runtime-ubuntu22.04

# Устанавливаем переменные окружения, чтобы избежать интерактивных запросов при установке
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Etc/UTC

# Устанавливаем системные зависимости: Python, pip и OpenCV
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    python3-opencv \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Создаем символическую ссылку для удобства
RUN ln -s /usr/bin/python3.10 /usr/bin/python

# Устанавливаем PyTorch, совместимый с CUDA 12.1
RUN pip3 install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Устанавливаем основную зависимость - segment-anything
RUN pip3 install --no-cache-dir git+https://github.com/facebookresearch/segment-anything.git

# Устанавливаем рабочую директорию в контейнере
WORKDIR /app

# Копируем исходный код нашего приложения
COPY ./app /app

# Эта команда будет выполняться по умолчанию при запуске контейнера, 
# но мы переопределим ее в docker-compose.yml для большей гибкости.
CMD ["python", "main.py"]
