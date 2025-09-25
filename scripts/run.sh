#!/bin/bash
echo "Allowing local connections to X server..."
xhost +local:docker

echo "Building and starting the container..."
# Используем --build, чтобы пересобрать образ, если были изменения в коде
docker-compose up --build

echo "Restoring X server permissions..."
xhost -local:docker
