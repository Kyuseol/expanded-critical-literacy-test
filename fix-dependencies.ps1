Write-Host "Installing react-beautiful-dnd in the frontend container..."
docker-compose exec frontend npm install react-beautiful-dnd@13.1.1

Write-Host "Restarting the frontend container..."
docker-compose restart frontend

Write-Host "Dependencies fixed!" 