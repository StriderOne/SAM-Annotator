#!/bin/bash
echo "Allowing local connections to X server..."
xhost +local:docker

echo "Pulling the latest image from Docker Hub..."
docker-compose pull

echo "Starting the container from the pulled image..."
docker-compose up

echo "Restoring X server permissions..."
xhost -local:docker
