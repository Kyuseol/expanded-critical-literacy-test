#!/bin/bash

echo "Installing react-beautiful-dnd in the frontend container..."
docker-compose exec frontend npm install react-beautiful-dnd@13.1.1

echo "Restarting the frontend container..."
docker-compose restart frontend

echo "Dependencies fixed!" 