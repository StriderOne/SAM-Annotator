#!/bin/bash
echo "Pushing the image to Docker Hub..."
echo "Make sure you have run 'docker login' first."
echo "And that the 'image' name in docker-compose.yml is correct."
docker-compose push
